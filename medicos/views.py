from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Medico, DisponibilidadeMedico
from django.http import HttpResponse, FileResponse, JsonResponse

# =========================
# CADASTRO DE DISPONIBILIDADE
# =========================
def cadastrar_disponibilidade(request):
    if request.method == 'POST':
        try:
            medico_id = request.POST.get('medico')
            data = request.POST.get('data')
            turno = request.POST.get('turno')

            if not medico_id or not data or not turno:
                messages.error(request, "Todos os campos são obrigatórios!")
                return redirect('cadastrar_disponibilidade')

            # Cria a disponibilidade
            DisponibilidadeMedico.objects.create(
                medico_id=medico_id,
                data=data,
                turno=turno
            )

            messages.success(request, "Disponibilidade cadastrada com sucesso!")
            return redirect('cadastrar_disponibilidade')

        except Exception as e:
            messages.error(request, f"Erro ao cadastrar disponibilidade: {str(e)}")
            return redirect('cadastrar_disponibilidade')

    # GET request
    medicos = Medico.objects.all()
    # Buscar todas as disponibilidades ordenadas da mais antiga para a mais recente
    disponibilidades = DisponibilidadeMedico.objects.select_related('medico').all().order_by('data', 'turno')

    context = {
        'medicos': medicos,
        'disponibilidades': disponibilidades
    }
    return render(request, 'medicos/cadastrar_disponibilidade.html', context)


# =========================
# CADASTRO DE MÉDICOS
# =========================
def cadastrar_medico(request):
    if request.method == 'POST':
        try:
            nome = request.POST.get('nome')
            sobrenome = request.POST.get('sobrenome')
            especialidade = request.POST.get('especialidade')
            email = request.POST.get('email')
            celular = request.POST.get('celular')

            if not nome or not sobrenome or not especialidade:
                messages.error(request, "Nome, sobrenome e especialidade são obrigatórios!")
                return redirect('cadastrar_medico')

            Medico.objects.create(
                nome=nome,
                sobrenome=sobrenome,
                especialidade=especialidade,
                email=email,
                celular=celular
            )

            messages.success(request, "Médico cadastrado com sucesso!")
            return redirect('listar_medicos')

        except Exception as e:
            messages.error(request, f"Erro ao cadastrar médico: {str(e)}")
            return redirect('cadastrar_medico')

    return render(request, 'medicos/cadastrar_medico.html')


# =========================
# LISTA DE MÉDICOS
# =========================
def listar_medicos(request):
    medicos = Medico.objects.all()
    return render(request, 'medicos/listar_medicos.html', {'medicos': medicos})


# views.py
def disponibilidades_medico(request, medico_id):
    disponibilidades = DisponibilidadeMedico.objects.filter(medico_id=medico_id).order_by('data')
    datas = [{"data": d.data.strftime("%Y-%m-%d")} for d in disponibilidades]
    return JsonResponse(datas, safe=False)
