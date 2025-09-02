from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.db.models import Sum, Q
from django.utils import timezone
from datetime import datetime, timedelta
from django.contrib import messages
from django.http import JsonResponse

from .models import Categoria, Conta, Transacao
from .forms import CategoriaForm, ContaForm, TransacaoForm, UserRegistrationForm

def register(request):
    """
    View para registro de novos usuários.
    """
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Faz login automático após o registro
            messages.success(request, "Cadastro realizado com sucesso!")
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'controle_financeiro/register.html', {'form': form})

@login_required
def dashboard(request):
    """
    View principal do dashboard que mostra um resumo das finanças do usuário.
    Requer que o usuário esteja autenticado.
    """
    # Obter contas do usuário
    contas = Conta.objects.filter(usuario=request.user)
    saldo_total = contas.aggregate(total=Sum('saldo'))['total'] or 0
    
    # Obter transações recentes
    transacoes_recentes = Transacao.objects.filter(usuario=request.user).order_by('-data')[:5]
    
    # Calcular totais de receitas e despesas do mês atual
    hoje = timezone.now().date()
    inicio_mes = hoje.replace(day=1)
    proximo_mes = (inicio_mes + timedelta(days=32)).replace(day=1)
    
    # Soma das receitas do mês atual que já foram recebidas
    receitas_mes = Transacao.objects.filter(
        usuario=request.user,
        tipo='R',
        data__gte=inicio_mes,
        data__lt=proximo_mes,
        status='P'
    ).aggregate(total=Sum('valor'))['total'] or 0
    
    # Soma das despesas do mês atual que já foram pagas
    despesas_mes = Transacao.objects.filter(
        usuario=request.user,
        tipo='D',
        data__gte=inicio_mes,
        data__lt=proximo_mes,
        status='P'
    ).aggregate(total=Sum('valor'))['total'] or 0
    
    # Calcular a pagar e a receber
    a_pagar = Transacao.objects.filter(
        usuario=request.user,
        tipo='D',
        status='A'
    ).aggregate(total=Sum('valor'))['total'] or 0
    
    a_receber = Transacao.objects.filter(
        usuario=request.user,
        tipo='R',
        status='A'
    ).aggregate(total=Sum('valor'))['total'] or 0
    
    context = {
        'contas': contas,
        'saldo_total': saldo_total,
        'transacoes_recentes': transacoes_recentes,
        'receitas_mes': receitas_mes,
        'despesas_mes': despesas_mes,
        'a_pagar': a_pagar,
        'a_receber': a_receber,
    }
    
    return render(request, 'controle_financeiro/dashboard.html', context)

# Views para Categorias
@login_required
def lista_categorias(request):
    """
    View para listar todas as categorias do usuário.
    """
    categorias = Categoria.objects.filter(usuario=request.user)
    return render(request, 'controle_financeiro/categorias/lista.html', {'categorias': categorias})

@login_required
def criar_categoria(request):
    """
    View para criar uma nova categoria.
    """
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            categoria = form.save(commit=False)
            categoria.usuario = request.user  # Associa a categoria ao usuário atual
            categoria.save()
            messages.success(request, "Categoria criada com sucesso!")
            return redirect('lista_categorias')
    else:
        form = CategoriaForm()
    
    return render(request, 'controle_financeiro/categorias/form.html', {'form': form})

@login_required
def editar_categoria(request, pk):
    """
    View para editar uma categoria existente.
    O parâmetro pk é o ID da categoria a ser editada.
    """
    categoria = get_object_or_404(Categoria, pk=pk, usuario=request.user)
    
    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, "Categoria atualizada com sucesso!")
            return redirect('lista_categorias')
    else:
        form = CategoriaForm(instance=categoria)
    
    return render(request, 'controle_financeiro/categorias/form.html', {'form': form, 'categoria': categoria})

@login_required
def excluir_categoria(request, pk):
    """
    View para excluir uma categoria.
    O parâmetro pk é o ID da categoria a ser excluída.
    """
    categoria = get_object_or_404(Categoria, pk=pk, usuario=request.user)
    
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, "Categoria excluída com sucesso!")
        return redirect('lista_categorias')
    
    return render(request, 'controle_financeiro/categorias/confirmar_exclusao.html', {'categoria': categoria})

# Views para Contas
@login_required
def lista_contas(request):
    """
    View para listar todas as contas do usuário.
    """
    contas = Conta.objects.filter(usuario=request.user)
    return render(request, 'controle_financeiro/contas/lista.html', {'contas': contas})

@login_required
def criar_conta(request):
    """
    View para criar uma nova conta.
    """
    if request.method == 'POST':
        form = ContaForm(request.POST)
        if form.is_valid():
            conta = form.save(commit=False)
            conta.usuario = request.user  # Associa a conta ao usuário atual
            conta.save()
            messages.success(request, "Conta criada com sucesso!")
            return redirect('lista_contas')
    else:
        form = ContaForm()
    
    return render(request, 'controle_financeiro/contas/form.html', {'form': form})

@login_required
def editar_conta(request, pk):
    """
    View para editar uma conta existente.
    O parâmetro pk é o ID da conta a ser editada.
    """
    conta = get_object_or_404(Conta, pk=pk, usuario=request.user)
    
    if request.method == 'POST':
        form = ContaForm(request.POST, instance=conta)
        if form.is_valid():
            form.save()
            messages.success(request, "Conta atualizada com sucesso!")
            return redirect('lista_contas')
    else:
        form = ContaForm(instance=conta)
    
    return render(request, 'controle_financeiro/contas/form.html', {'form': form, 'conta': conta})

@login_required
def excluir_conta(request, pk):
    """
    View para excluir uma conta.
    O parâmetro pk é o ID da conta a ser excluída.
    Verifica se existem transações associadas antes de excluir.
    """
    conta = get_object_or_404(Conta, pk=pk, usuario=request.user)
    
    if request.method == 'POST':
        # Verificar se existem transações associadas
        if Transacao.objects.filter(conta=conta).exists():
            messages.error(request, "Não é possível excluir esta conta pois existem transações associadas a ela.")
            return redirect('lista_contas')
        
        conta.delete()
        messages.success(request, "Conta excluída com sucesso!")
        return redirect('lista_contas')
    
    return render(request, 'controle_financeiro/contas/confirmar_exclusao.html', {'conta': conta})

# Views para Transações
@login_required
def lista_transacoes(request):
    """
    View para listar todas as transações do usuário.
    Inclui filtros por tipo, status e período.
    """
    # Filtros
    tipo = request.GET.get('tipo', '')
    status = request.GET.get('status', '')
    data_inicio = request.GET.get('data_inicio', '')
    data_fim = request.GET.get('data_fim', '')
    
    transacoes = Transacao.objects.filter(usuario=request.user).order_by('-data')
    
    # Aplicar filtros se fornecidos
    if tipo:
        transacoes = transacoes.filter(tipo=tipo)
    
    if status:
        transacoes = transacoes.filter(status=status)
    
    if data_inicio:
        data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
        transacoes = transacoes.filter(data__gte=data_inicio)
    
    if data_fim:
        data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
        transacoes = transacoes.filter(data__lte=data_fim)
    
    return render(request, 'controle_financeiro/transacoes/lista.html', {
        'transacoes': transacoes,
        'filtros': {
            'tipo': tipo,
            'status': status,
            'data_inicio': data_inicio,
            'data_fim': data_fim,
        }
    })

@login_required
def criar_transacao(request):
    """
    View para criar uma nova transação.
    """
    if request.method == 'POST':
        form = TransacaoForm(request.POST, user=request.user)
        if form.is_valid():
            transacao = form.save(commit=False)
            transacao.usuario = request.user  # Associa a transação ao usuário atual
            transacao.save()
            messages.success(request, "Transação registrada com sucesso!")
            return redirect('lista_transacoes')
    else:
        form = TransacaoForm(user=request.user)
    
    return render(request, 'controle_financeiro/transacoes/form.html', {'form': form})

@login_required
def editar_transacao(request, pk):
    """
    View para editar uma transação existente.
    O parâmetro pk é o ID da transação a ser editada.
    """
    transacao = get_object_or_404(Transacao, pk=pk, usuario=request.user)
    
    if request.method == 'POST':
        form = TransacaoForm(request.POST, instance=transacao, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Transação atualizada com sucesso!")
            return redirect('lista_transacoes')
    else:
        form = TransacaoForm(instance=transacao, user=request.user)
    
    return render(request, 'controle_financeiro/transacoes/form.html', {'form': form, 'transacao': transacao})

@login_required
def excluir_transacao(request, pk):
    """
    View para excluir uma transação.
    O parâmetro pk é o ID da transação a ser excluída.
    """
    transacao = get_object_or_404(Transacao, pk=pk, usuario=request.user)
    
    if request.method == 'POST':
        transacao.delete()  # O método delete sobrescrito atualizará o saldo da conta
        messages.success(request, "Transação excluída com sucesso!")
        return redirect('lista_transacoes')
    
    return render(request, 'controle_financeiro/transacoes/confirmar_exclusao.html', {'transacao': transacao})

# Views para Relatórios
@login_required
def relatorio_mensal(request):
    """
    View para gerar relatório mensal de receitas e despesas.
    Mostra dados por mês para o ano selecionado.
    Versão simplificada sem gráficos.
    """
    # Dicionário de meses em português
    meses_portugues = {
        1: 'Janeiro',
        2: 'Fevereiro',
        3: 'Março',
        4: 'Abril',
        5: 'Maio',
        6: 'Junho',
        7: 'Julho',
        8: 'Agosto',
        9: 'Setembro',
        10: 'Outubro',
        11: 'Novembro',
        12: 'Dezembro'
    }
    
    ano = int(request.GET.get('ano', timezone.now().year))
    
    # Dados para a tabela de receitas e despesas por mês
    dados_mensais = []
    total_receitas_ano = 0
    total_despesas_ano = 0
    
    for mes in range(1, 13):
        inicio_mes = datetime(ano, mes, 1).date()
        if mes == 12:
            fim_mes = datetime(ano + 1, 1, 1).date()
        else:
            fim_mes = datetime(ano, mes + 1, 1).date()
        
        # Soma das receitas do mês
        receitas = Transacao.objects.filter(
            usuario=request.user,
            tipo='R',
            status='P',
            data__gte=inicio_mes,
            data__lt=fim_mes
        ).aggregate(total=Sum('valor'))['total'] or 0
        
        # Soma das despesas do mês
        despesas = Transacao.objects.filter(
            usuario=request.user,
            tipo='D',
            status='P',
            data__gte=inicio_mes,
            data__lt=fim_mes
        ).aggregate(total=Sum('valor'))['total'] or 0
        
        # Converter para float para garantir cálculos corretos
        receitas_float = float(receitas)
        despesas_float = float(despesas)
        
        # Acumular totais anuais
        total_receitas_ano += receitas_float
        total_despesas_ano += despesas_float
        
        dados_mensais.append({
            'mes': mes,
            'nome_mes': meses_portugues[mes],  # Usar o nome do mês em português
            'receitas': receitas_float,
            'despesas': despesas_float,
            'saldo': receitas_float - despesas_float
        })

    context = {
        'ano': ano,
        'dados_mensais': dados_mensais,
        'total_receitas_ano': total_receitas_ano,
        'total_despesas_ano': total_despesas_ano,
    }
    return render(request, 'controle_financeiro/relatorios/mensal.html', context)
    
@login_required
def relatorio_fluxo_caixa(request):
    """
    View para gerar relatório de fluxo de caixa.
    Mostra todas as transações em um período com saldo acumulado.
    """
    # Obter parâmetros de filtro
    data_inicio = request.GET.get('data_inicio', '')
    data_fim = request.GET.get('data_fim', '')
    
    hoje = timezone.now().date()
    
    # Valores padrão se não forem fornecidos
    if not data_inicio:
        data_inicio = hoje.replace(day=1)  # Primeiro dia do mês atual
    else:
        data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
    
    if not data_fim:
        # Último dia do mês atual
        proximo_mes = (hoje.replace(day=1) + timedelta(days=32)).replace(day=1)
        data_fim = proximo_mes - timedelta(days=1)
    else:
        data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
    
    # Obter todas as transações no período
    transacoes = Transacao.objects.filter(
        usuario=request.user,
        data__gte=data_inicio,
        data__lte=data_fim,
        status='P'
    ).order_by('data')
    
    # Calcular saldo inicial (saldo antes do período)
    saldo_inicial = 0
    for conta in Conta.objects.filter(usuario=request.user):
        # Somar todas as receitas antes do período
        receitas_anteriores = Transacao.objects.filter(
            usuario=request.user,
            conta=conta,
            tipo='R',
            data__lt=data_inicio,
            status='P'
        ).aggregate(total=Sum('valor'))['total'] or 0
        
        # Subtrair todas as despesas antes do período
        despesas_anteriores = Transacao.objects.filter(
            usuario=request.user,
            conta=conta,
            tipo='D',
            data__lt=data_inicio,
            status='P'
        ).aggregate(total=Sum('valor'))['total'] or 0
        
        saldo_inicial += receitas_anteriores - despesas_anteriores
    
    # Preparar dados para o relatório
    fluxo_caixa = []
    saldo_acumulado = saldo_inicial
    
    for transacao in transacoes:
        if transacao.tipo == 'R':
            saldo_acumulado += transacao.valor
        else:
            saldo_acumulado -= transacao.valor
        
        fluxo_caixa.append({
            'data': transacao.data,
            'descricao': transacao.descricao,
            'categoria': transacao.categoria.nome if transacao.categoria else 'Sem categoria',
            'conta': transacao.conta.nome,
            'tipo': transacao.get_tipo_display(),
            'valor': transacao.valor,
            'saldo_acumulado': saldo_acumulado
        })
    
    # Calcular totais
    total_receitas = Transacao.objects.filter(
        usuario=request.user,
        tipo='R',
        data__gte=data_inicio,
        data__lte=data_fim,
        status='P'
    ).aggregate(total=Sum('valor'))['total'] or 0
    
    total_despesas = Transacao.objects.filter(
        usuario=request.user,
        tipo='D',
        data__gte=data_inicio,
        data__lte=data_fim,
        status='P'
    ).aggregate(total=Sum('valor'))['total'] or 0
    
    context = {
        'data_inicio': data_inicio,
        'data_fim': data_fim,
        'saldo_inicial': saldo_inicial,
        'fluxo_caixa': fluxo_caixa,
        'total_receitas': total_receitas,
        'total_despesas': total_despesas,
        'saldo_final': saldo_inicial + total_receitas - total_despesas,
    }
    
    return render(request, 'controle_financeiro/relatorios/fluxo_caixa.html', context)

@login_required
def relatorio_previsao(request):
    """
    View para gerar relatório de previsão financeira.
    Mostra contas a pagar e a receber futuras.
    """
    hoje = timezone.now().date()
    
    # Obter todas as transações a pagar/receber futuras
    transacoes_futuras = Transacao.objects.filter(
        usuario=request.user,
        status='A',
        data_vencimento__gte=hoje
    ).order_by('data_vencimento')
    
    # Separar por tipo
    a_pagar = transacoes_futuras.filter(tipo='D')
    a_receber = transacoes_futuras.filter(tipo='R')
    
    # Calcular totais
    total_a_pagar = a_pagar.aggregate(total=Sum('valor'))['total'] or 0
    total_a_receber = a_receber.aggregate(total=Sum('valor'))['total'] or 0
    
    # Obter saldo atual
    saldo_atual = Conta.objects.filter(usuario=request.user).aggregate(total=Sum('saldo'))['total'] or 0
    
    # Calcular saldo previsto
    saldo_previsto = saldo_atual + total_a_receber - total_a_pagar
    
    context = {
        'a_pagar': a_pagar,
        'a_receber': a_receber,
        'total_a_pagar': total_a_pagar,
        'total_a_receber': total_a_receber,
        'saldo_atual': saldo_atual,
        'saldo_previsto': saldo_previsto,
    }
    
    return render(request, 'controle_financeiro/relatorios/previsao.html', context)