from django import forms
from .models import Categoria, Conta, Transacao
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class UserRegistrationForm(UserCreationForm):
    """
    Formulário para registro de novos usuários.
    Estende o UserCreationForm padrão do Django para incluir o campo de e-mail.
    """
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

class CategoriaForm(forms.ModelForm):
    """
    Formulário para criação e edição de categorias.
    """
    class Meta:
        model = Categoria
        fields = ['nome', 'tipo']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo': forms.Select(attrs={'class': 'form-control'}),
        }

class ContaForm(forms.ModelForm):
    """
    Formulário para criação e edição de contas.
    """
    class Meta:
        model = Conta
        fields = ['nome', 'saldo']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'saldo': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class TransacaoForm(forms.ModelForm):
    """
    Formulário para criação e edição de transações.
    Filtra as categorias e contas disponíveis para o usuário atual.
    """
    class Meta:
        model = Transacao
        fields = ['descricao', 'valor', 'data', 'tipo', 'categoria', 'conta', 'status', 'data_vencimento', 'observacao']
        widgets = {
            'descricao': forms.TextInput(attrs={'class': 'form-control'}),
            'valor': forms.NumberInput(attrs={'class': 'form-control'}),
            'data': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'tipo': forms.Select(attrs={'class': 'form-control'}),
            'categoria': forms.Select(attrs={'class': 'form-control'}),
            'conta': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'data_vencimento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'observacao': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        """
        Sobrescreve o método __init__ para filtrar as categorias e contas
        disponíveis para o usuário atual.
        """
        user = kwargs.pop('user', None)
        super(TransacaoForm, self).__init__(*args, **kwargs)
        
        if user:
            # Filtra as categorias e contas do usuário atual
            self.fields['categoria'].queryset = Categoria.objects.filter(usuario=user)
            self.fields['conta'].queryset = Conta.objects.filter(usuario=user)