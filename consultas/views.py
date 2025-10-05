from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Sum
from django.db.models.functions import ExtractMonth
from datetime import datetime
from collections import Counter

from .models import Consulta
from medicos.models import DisponibilidadeMedico, Medico
from clientes.models import Cliente
from servicos.models import Servico
from .forms import ConsultaForm

# ---------------------- VIEWS PRINCIPAIS ----------------------

def listar_consultas(request):
    consultas = Consulta.objects.all()
    return render(request, "consultas/listar_consultas.html", {"consultas": consultas})


def dashboard_consultas(request):
    return render(request, 'consultas/painel.html')


def painel_consultas(request):
    today = timezone.localdate()
    consultas_hoje = Consulta.objects.filter(inicio__date=today)
    medicos_disponiveis_hoje = DisponibilidadeMedico.objects.filter(data=today).values('medico').distinct().count()
    consultas_mes = Consulta.objects.filter(inicio__year=today.year, inicio__month=today.month).count()
    canceladas = Consulta.objects.filter(status='cancelado').count()

    proximas_consultas = Consulta.objects.filter(inicio__gte=timezone.now()).order_by('inicio')[:12]
    disponibilidades = DisponibilidadeMedico.objects.filter(data__gte=today).order_by('data')[:30]

    context = {
        'consultas_hoje_count': consultas_hoje.count(),
        'medicos_disponiveis_hoje': medicos_disponiveis_hoje,
        'consultas_mes': consultas_mes,
        'canceladas': canceladas,
        'proximas_consultas': proximas_consultas,
        'disponibilidades': disponibilidades,
    }
    return render(request, 'consultas/painel.html', context)


def eventos_json(request):
    start = request.GET.get('start')
    end = request.GET.get('end')
    qs = Consulta.objects.all()
    if start and end:
        try:
            start_dt = datetime.fromisoformat(start)
            end_dt = datetime.fromisoformat(end)
            qs = qs.filter(fim__gte=start_dt, inicio__lte=end_dt)
        except Exception:
            pass

    events = []
    for c in qs:
        title = f"{c.medico.nome} - {c.paciente.nome}"
        color = '#28a745' if c.status == 'confirmado' else '#ffc107' if c.status=='pendente' else '#dc3545'
        events.append({
            'id': c.id,
            'title': title,
            'start': c.inicio.isoformat(),
            'end': c.fim.isoformat(),
            'backgroundColor': color,
            'borderColor': color,
            'textColor': '#000000',
            'status': c.status,
        })
    return JsonResponse(events, safe=False)


def novo_agendamento(request):
    if request.method == 'POST':
        paciente_id = request.POST.get('paciente')
        medico_id = request.POST.get('medico')
        data = request.POST.get('data')
        hora_inicio = request.POST.get('hora_inicio')
        hora_fim = request.POST.get('hora_fim')
        observacoes = request.POST.get('observacoes', '')
        status = request.POST.get('status', 'pendente')

        try:
            inicio = datetime.fromisoformat(f"{data}T{hora_inicio}")
            fim = datetime.fromisoformat(f"{data}T{hora_fim}")
        except Exception:
            messages.error(request, "Data/hora inválida.")
            return redirect('painel_consultas')

        medico = get_object_or_404(Medico, id=medico_id)
        paciente = get_object_or_404(Cliente, id=paciente_id)

        disponivel = DisponibilidadeMedico.objects.filter(
            medico=medico,
            data=inicio.date(),
        ).exists()
        if not disponivel:
            messages.error(request, "Médico não possui disponibilidade cadastrada para esse horário.")
            return redirect('painel_consultas')

        overlap = Consulta.objects.filter(
            medico=medico,
            inicio__lt=fim,
            fim__gt=inicio,
            status__in=['pendente', 'confirmado']
        ).exists()
        if overlap:
            messages.error(request, "Já existe uma consulta naquele horário para este médico.")
            return redirect('painel_consultas')

        Consulta.objects.create(
            paciente=paciente,
            medico=medico,
            inicio=inicio,
            fim=fim,
            observacoes=observacoes,
            status=status
        )
        messages.success(request, "Agendamento criado com sucesso.")
        return redirect('painel_consultas')

    pacientes = Cliente.objects.all()
    medicos = Medico.objects.all()
    return render(request, 'consultas/novo_agendamento.html', {'pacientes': pacientes, 'medicos': medicos})


# ---------------------- PAINEL DE RELATÓRIOS ----------------------

def painel_relatorios(request):
    return render(request, "consultas/painel.html")


def get_dados_painel(request):
    import calendar
    from django.utils import timezone

    tipo = request.GET.get('tipo')
    periodo = request.GET.get('periodo')  # no formato yyyy-mm
    valores = []
    labels = []

    # Filtrar serviços realizados
    servicos = Servico.objects.filter(status="realizada", data_agendada__isnull=False)

    # Filtrar por período se fornecido
    if periodo:
        try:
            ano, mes = map(int, periodo.split('-'))
            servicos = servicos.filter(data_agendada__year=ano, data_agendada__month=mes)
            labels_periodo = [calendar.month_name[mes]]
        except:
            labels_periodo = []
    else:
        ano_atual = timezone.localdate().year
        servicos = servicos.filter(data_agendada__year=ano_atual)
        labels_periodo = [calendar.month_name[m] for m in range(1,13)]

    if tipo == "consultas":
        if periodo:
            valores = [servicos.count()]
            labels = labels_periodo
        else:
            valores = [0]*12
            for s in servicos:
                mes = s.data_agendada.month
                valores[mes-1] += 1
            labels = labels_periodo

    elif tipo == "dinheiro":
        if periodo:
            total = sum([float(s.preco_total) for s in servicos])
            valores = [total]
            labels = labels_periodo
        else:
            valores = [0]*12
            for s in servicos:
                mes = s.data_agendada.month
                valores[mes-1] += float(s.preco_total)
            labels = labels_periodo

    elif tipo == "especialidade":
        # Contar serviços por especialidade usando Python
        espec_list = []
        for s in servicos:
            if s.medico and hasattr(s.medico, 'especialidade'):
                espec_list.append(s.medico.especialidade.titulo if hasattr(s.medico.especialidade, 'titulo') else str(s.medico.especialidade))
            else:
                espec_list.append("Sem especialidade")

        from collections import Counter
        contagem = Counter(espec_list)
        total = sum(contagem.values())
        labels = list(contagem.keys())
        # Converter para percentual
        valores = [round((v/total)*100,2) for v in contagem.values()] if total > 0 else []

    return JsonResponse({'labels': labels, 'valores': valores})
