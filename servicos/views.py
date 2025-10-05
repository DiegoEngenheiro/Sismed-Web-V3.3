from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, FileResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.db import transaction
from datetime import date, datetime
from io import BytesIO
from urllib.parse import quote
from fpdf import FPDF
import json
from django.views.decorators.http import require_POST
from django.db.models import Sum

from .forms import FormServico
from .models import Servico, ServicoAdicional, CategoriaConsulta
from medicos.models import Medico, DisponibilidadeMedico
from consultas.models import Consulta

# -------------------- DASHBOARD --------------------
import locale
locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')

def dashboard(request):
    hoje = date.today()
    consultas_hoje = Servico.objects.filter(data_agendada=hoje).order_by('horario')
    proximas_consultas = Servico.objects.filter(data_agendada__gt=hoje).order_by('data_agendada', 'horario')
    total_medicos = Medico.objects.count()
    medicos = Medico.objects.all()

    data_hoje_formatada = hoje.strftime('%A, %d de %B de %Y')

    volume_financeiro = Servico.objects.filter(status="realizada").aggregate(total=Sum('preco'))['total'] or 0

    context = {
        'consultas_hoje': consultas_hoje,
        'proximas_consultas': proximas_consultas,
        'total_medicos': total_medicos,
        'medicos': medicos,
        'data_hoje_formatada': data_hoje_formatada,
        'volume_financeiro': volume_financeiro,
    }
    return render(request, 'dashboard.html', context)

# -------------------- NOVO SERVIÇO --------------------
def novo_servico(request):
    medicos = Medico.objects.all()

    if request.method == "GET":
        form = FormServico()
        return render(request, 'novo_servico.html', {'form': form, 'medicos': medicos})

    elif request.method == "POST":
        form = FormServico(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    servico = form.save(commit=False)

                    categorias = form.cleaned_data.get('categoria_consulta')
                    preco_total = 0
                    if categorias:
                        preco_total = sum([c.preco for c in categorias])

                    servico.preco = preco_total
                    servico.save()
                    form.save_m2m()

                    numero_cliente = servico.cliente.celular if servico.cliente else None
                    if numero_cliente:
                        numero_cliente = numero_cliente.replace("-", "").replace(" ", "")
                        if not numero_cliente.startswith("55"):
                            numero_cliente = f"55{numero_cliente}"

                    especialidades = ", ".join([c.get_titulo_display() for c in categorias]) if categorias else "Não informado"
                    data_formatada = servico.data_agendada or "Não informada"
                    hora_formatada = servico.horario.strftime("%H:%M") if servico.horario else "Não informada"

                    mensagem = (
                        f"Olá {servico.cliente.nome}, sua consulta foi agendada!\n\n"
                        f"📌 Especialidade: {especialidades}\n"
                        f"📅 Data: {data_formatada}\n"
                        f"⏰ Horário: {hora_formatada}\n"
                        f"📍 Local: {servico.local}\n"
                        f"👨‍⚕️ Médico: {servico.medico.nome if servico.medico else 'Não informado'}\n"
                        f"💲 Valor: R$ {preco_total:.2f}\n\n"
                        f"Agradecemos pela preferência! 🙏"
                    )

                    return JsonResponse({
                        "success": True,
                        "whatsapp_url": f"https://web.whatsapp.com/send?phone={numero_cliente}&text={quote(mensagem)}" if numero_cliente else None
                    })

            except Exception as e:
                return JsonResponse({"success": False, "error": str(e)})
        else:
            errors = form.errors.as_json()
            return JsonResponse({"success": False, "errors": errors})

# -------------------- ABRIR WHATSAPP --------------------
def abrir_whatsapp(request, numero, mensagem):
    mensagem_codificada = quote(mensagem)
    url_whatsapp = f"https://web.whatsapp.com/send?phone={numero}&text={mensagem_codificada}"
    return redirect(url_whatsapp)

# -------------------- LISTAR SERVIÇOS --------------------
def listar_servico(request):
    servicos = Servico.objects.all()

    mes = request.GET.get('mes')
    if mes:
        ano, numero_mes = mes.split('-')
        servicos = servicos.filter(data_agendada__year=int(ano), data_agendada__month=int(numero_mes))

    status = request.GET.get('status')
    if status:
        servicos = servicos.filter(status=status)

    total_realizado = sum([s.preco_total for s in servicos if s.status == 'realizada'])

    context = {
        'servicos': servicos,
        'total_realizado': total_realizado
    }
    return render(request, 'servicos/listar_servico.html', context)

# -------------------- DETALHE DE SERVIÇO --------------------
def servico(request, identificador):
    servico = get_object_or_404(Servico, identificador=identificador)
    return render(request, 'servico.html', {'servico': servico})

# -------------------- GERAR ORDEM DE SERVIÇO --------------------
def gerar_os(request, identificador):
    servico = get_object_or_404(Servico, identificador=identificador)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 12)
    pdf.set_fill_color(240, 240, 240)

    pdf.cell(35, 10, 'Cliente:', 1, 0, 'L', 1)
    pdf.cell(0, 10, f'{servico.cliente.nome}', 1, 1, 'L', 1)

    pdf.cell(35, 10, 'Consultas:', 1, 0, 'L', 1)
    categorias_consulta = servico.categoria_consulta.all()
    for i, categoria in enumerate(categorias_consulta):
        pdf.cell(0, 10, f'- {categoria.get_titulo_display()}', 1, 1, 'L', 1)
        if not i == len(categorias_consulta) - 1:
            pdf.cell(35, 10, '', 0, 0)

    pdf.cell(35, 10, 'Data:', 1, 0, 'L', 1)
    pdf.cell(0, 10, f'{servico.data_agendada or "Não informada"}', 1, 1, 'L', 1)

    pdf.cell(35, 10, 'Horário:', 1, 0, 'L', 1)
    pdf.cell(0, 10, f'{servico.horario.strftime("%H:%M") if servico.horario else "Não informado"}', 1, 1, 'L', 1)

    pdf.cell(35, 10, 'Médico:', 1, 0, 'L', 1)
    pdf.cell(0, 10, f'{servico.medico.nome if servico.medico else "Não informado"}', 1, 1, 'L', 1)

    pdf.cell(35, 10, 'Protocolo:', 1, 0, 'L', 1)
    pdf.cell(0, 10, f'{servico.protocole}', 1, 1, 'L', 1)

    pdf_content = pdf.output(dest='S').encode('latin1')
    pdf_bytes = BytesIO(pdf_content)
    return FileResponse(pdf_bytes, as_attachment=True, filename=f"os-{servico.protocole}.pdf")

# -------------------- SERVIÇO ADICIONAL --------------------
def servico_adicional(request):
    identificador_servico = request.POST.get('identificador_servico')
    titulo = request.POST.get('titulo')
    descricao = request.POST.get('descricao')
    preco = request.POST.get('preco')

    try:
        servico_adicional = ServicoAdicional.objects.create(
            titulo=titulo,
            descricao=descricao,
            preco=preco
        )
        servico = Servico.objects.get(identificador=identificador_servico)
        servico.servicos_adicionais.add(servico_adicional)
        servico.save()
        return HttpResponse("Salvo")
    except Exception as e:
        return HttpResponse(f"Erro ao salvar serviço adicional: {e}", status=400)

# -------------------- EXCLUIR SERVIÇO --------------------
def excluir_servico(request, identificador):
    servico = get_object_or_404(Servico, identificador=identificador)
    servico.delete()
    messages.success(request, 'Serviço excluído com sucesso!')
    return redirect('listar_servico')

# -------------------- ATUALIZAR STATUS --------------------
@require_POST
def atualizar_status(request, identificador, novo_status):
    try:
        servico = get_object_or_404(Servico, identificador=identificador)
        if novo_status not in ["realizada", "cancelada", "pendente"]:
            return JsonResponse({"success": False, "message": "Status inválido"}, status=400)
        servico.status = novo_status
        servico.save()
        return JsonResponse({"success": True})
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)

# -------------------- CRIAR CATEGORIA --------------------
@csrf_exempt
def criar_categoria_consulta(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            titulo = data.get("titulo")
            preco = data.get("preco")
            if not titulo or not preco:
                return JsonResponse({"success": False, "error": "Dados inválidos."})
            categoria = CategoriaConsulta.objects.create(titulo=titulo, preco=preco)
            return JsonResponse({"success": True, "id": categoria.id})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)})
    return JsonResponse({"success": False, "error": "Método inválido"})

# -------------------- DISPONIBILIDADES DE MÉDICO (JSON) --------------------
def disponibilidades_medico(request, medico_id):
    hoje = date.today()
    disponibilidades = (
        DisponibilidadeMedico.objects
        .filter(medico_id=medico_id, data__gte=hoje)
        .order_by('data')
        .distinct()
    )

    datas = [
        {
            "data": d.data.strftime("%Y-%m-%d"),
            "horario": d.horario.strftime("%H:%M") if hasattr(d, "horario") and d.horario else None
        }
        for d in disponibilidades
    ]
    return JsonResponse(datas, safe=False)
