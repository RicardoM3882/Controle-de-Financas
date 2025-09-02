from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Categoria(models.Model):
    """
    Modelo para categorias de transações financeiras.
    Cada categoria pode ser de receita ou despesa.
    """
    TIPO_CHOICES = [
        ('R', 'Receita'),
        ('D', 'Despesa'),
    ]
    
    nome = models.CharField(max_length=100)  # Nome da categoria
    tipo = models.CharField(max_length=1, choices=TIPO_CHOICES)  # Tipo: Receita ou Despesa
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)  # Usuário proprietário da categoria
    
    def __str__(self):
        return f"{self.nome} ({self.get_tipo_display()})"
    
    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"

class Conta(models.Model):
    """
    Modelo para contas financeiras (ex: conta corrente, poupança, etc).
    Cada conta tem um saldo que é atualizado automaticamente com as transações.
    """
    nome = models.CharField(max_length=100)  # Nome da conta
    saldo = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Saldo atual da conta
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)  # Usuário proprietário da conta
    
    def __str__(self):
        return f"{self.nome} - R$ {self.saldo}"
    
    class Meta:
        verbose_name = "Conta"
        verbose_name_plural = "Contas"

class Transacao(models.Model):
    """
    Modelo para transações financeiras (receitas e despesas).
    Cada transação afeta o saldo da conta associada quando é marcada como paga/recebida.
    """
    TIPO_CHOICES = [
        ('R', 'Receita'),
        ('D', 'Despesa'),
    ]
    
    STATUS_CHOICES = [
        ('P', 'Pago/Recebido'),
        ('A', 'A pagar/receber'),
    ]
    
    descricao = models.CharField(max_length=200)  # Descrição da transação
    valor = models.DecimalField(max_digits=10, decimal_places=2)  # Valor da transação
    data = models.DateField(default=timezone.now)  # Data da transação
    tipo = models.CharField(max_length=1, choices=TIPO_CHOICES)  # Tipo: Receita ou Despesa
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True)  # Categoria da transação
    conta = models.ForeignKey(Conta, on_delete=models.CASCADE)  # Conta associada à transação
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='P')  # Status: Pago/Recebido ou A pagar/receber
    data_vencimento = models.DateField(null=True, blank=True)  # Data de vencimento (para transações a pagar/receber)
    observacao = models.TextField(blank=True, null=True)  # Observações adicionais
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)  # Usuário proprietário da transação
    
    def __str__(self):
        return f"{self.descricao} - R$ {self.valor} ({self.get_tipo_display()})"
    
    def save(self, *args, **kwargs):
        """
        Sobrescreve o método save para atualizar o saldo da conta
        quando uma transação é criada, atualizada ou tem seu status alterado.
        """
        # Atualiza o saldo da conta apenas se a transação estiver paga/recebida
        if self.status == 'P':
            # Se for uma nova transação (sem ID ainda)
            if not self.id:
                if self.tipo == 'R':
                    self.conta.saldo += self.valor  # Aumenta o saldo para receitas
                else:
                    self.conta.saldo -= self.valor  # Diminui o saldo para despesas
                self.conta.save()
            else:
                # Se for uma atualização, recupera a transação antiga
                antiga = Transacao.objects.get(id=self.id)
                # Se o status mudou para pago/recebido
                if antiga.status != 'P' and self.status == 'P':
                    if self.tipo == 'R':
                        self.conta.saldo += self.valor
                    else:
                        self.conta.saldo -= self.valor
                    self.conta.save()
                # Se o valor mudou e já estava pago/recebido
                elif antiga.status == 'P' and self.status == 'P':
                    if self.tipo == 'R':
                        self.conta.saldo = self.conta.saldo - antiga.valor + self.valor
                    else:
                        self.conta.saldo = self.conta.saldo + antiga.valor - self.valor
                    self.conta.save()
        
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        """
        Sobrescreve o método delete para atualizar o saldo da conta
        quando uma transação é excluída.
        """
        # Se a transação estiver paga/recebida, atualiza o saldo ao excluir
        if self.status == 'P':
            if self.tipo == 'R':
                self.conta.saldo -= self.valor  # Diminui o saldo para receitas excluídas
            else:
                self.conta.saldo += self.valor  # Aumenta o saldo para despesas excluídas
            self.conta.save()
        
        super().delete(*args, **kwargs)
    
    class Meta:
        verbose_name = "Transação"
        verbose_name_plural = "Transações"