from abc import ABC, abstractmethod
from typing import List, Dict, Any
from datetime import datetime

# ============================================
# 1. INTERFACE DO OBSERVER (PADRÃO OBSERVER)
# ============================================

class Observer(ABC):
    """Interface abstrata para todos os observadores."""
    
    @abstractmethod
    def update(self, pedido: 'Pedido', status_anterior: str, status_novo: str) -> None:
        """
        Método chamado quando o status do pedido é alterado.
        
        Args:
            pedido: Referência ao pedido que foi alterado
            status_anterior: Status anterior do pedido
            status_novo: Novo status do pedido
        """
        pass


# ============================================
# 2. OBSERVADORES CONCRETOS
# ============================================

class EmailObserver(Observer):
    """Observador que simula o envio de notificações por e-mail."""
    
    def update(self, pedido: 'Pedido', status_anterior: str, status_novo: str) -> None:
        """Envia uma notificação por e-mail sobre a mudança de status."""
        print(f"[E-MAIL] Notificação enviada para cliente {pedido.cliente}")
        print(f"  Pedido #{pedido.id} alterou status:")
        print(f"  De: {status_anterior} → Para: {status_novo}")
        print(f"  Total do pedido: R${pedido.calcular_total():.2f}")
        print(f"  Data da alteração: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print("-" * 50)


class LogObserver(Observer):
    """Observador que registra mudanças de status em um log do sistema."""
    
    def __init__(self, arquivo_log: str = "pedidos.log"):
        self.arquivo_log = arquivo_log
    
    def update(self, pedido: 'Pedido', status_anterior: str, status_novo: str) -> None:
        """Registra a mudança de status em um arquivo de log."""
        mensagem = (
            f"[LOG] [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
            f"Pedido #{pedido.id} | "
            f"Status: {status_anterior} → {status_novo} | "
            f"Cliente: {pedido.cliente} | "
            f"Total: R${pedido.calcular_total():.2f}"
        )
        
        # Simulação: em um sistema real, escreveríamos em um arquivo
        print(mensagem)
        # Exemplo de escrita em arquivo (comentado para demonstração):
        # with open(self.arquivo_log, 'a') as f:
        #     f.write(mensagem + '\n')


class TelaObserver(Observer):
    """Observador que exibe notificações na interface do usuário."""
    
    def update(self, pedido: 'Pedido', status_anterior: str, status_novo: str) -> None:
        """Exibe uma notificação na interface gráfica do sistema."""
        print("[INTERFACE] Notificação exibida na tela:")
        print(f"  ⚡ Status do Pedido #{pedido.id} Atualizado!")
        print(f"  📋 Status: {status_anterior} → {status_novo}")
        print(f"  👤 Cliente: {pedido.cliente}")
        print(f"  📦 Itens: {len(pedido.produtos)} produto(s)")
        print(f"  💰 Valor Total: R${pedido.calcular_total():.2f}")
        print("-" * 50)


# ============================================
# 3. CLASSE PRODUTO
# ============================================

class Produto:
    """Classe que representa um produto no sistema."""
    
    def __init__(self, nome: str, preco: float):
        """
        Inicializa um novo produto.
        
        Args:
            nome: Nome do produto
            preco: Preço do produto em reais
        """
        self.nome = nome
        self.preco = preco
    
    def __str__(self) -> str:
        return f"{self.nome} - R${self.preco:.2f}"


# ============================================
# 4. CLASSE PEDIDO (SUBJECT)
# ============================================

class Pedido:
    """
    Classe que representa um pedido no sistema.
    Atua como Subject no padrão Observer.
    """
    
    # Status possíveis para um pedido
    STATUS_PENDENTE = "Pendente"
    STATUS_PAGO = "Pago"
    STATUS_ENVIADO = "Enviado"
    STATUS_ENTREGUE = "Entregue"
    STATUS_CANCELADO = "Cancelado"
    
    # Contador para gerar IDs únicos
    _contador_id = 1
    
    def __init__(self, cliente: str):
        """
        Inicializa um novo pedido.
        
        Args:
            cliente: Nome do cliente que fez o pedido
        """
        self.id = Pedido._contador_id
        Pedido._contador_id += 1
        
        self.cliente = cliente
        self.produtos: List[Produto] = []
        self._status = self.STATUS_PENDENTE
        self._observadores: List[Observer] = []
    
    @property
    def status(self) -> str:
        """Getter para o status do pedido."""
        return self._status
    
    @status.setter
    def status(self, novo_status: str) -> None:
        """
        Setter para o status do pedido.
        Notifica todos os observadores quando o status é alterado.
        
        Args:
            novo_status: Novo status do pedido
        """
        if novo_status != self._status:
            status_anterior = self._status
            self._status = novo_status
            self._notificar_observadores(status_anterior, novo_status)
    
    def adicionar_produto(self, produto: Produto) -> None:
        """
        Adiciona um produto ao pedido.
        
        Args:
            produto: Produto a ser adicionado
        """
        self.produtos.append(produto)
    
    def calcular_total(self) -> float:
        """
        Calcula o valor total do pedido.
        
        Returns:
            Soma dos preços de todos os produtos
        """
        return sum(produto.preco for produto in self.produtos)
    
    def adicionar_observador(self, observador: Observer) -> None:
        """
        Adiciona um observador à lista de observadores.
        
        Args:
            observador: Observador a ser adicionado
        """
        if observador not in self._observadores:
            self._observadores.append(observador)
    
    def remover_observador(self, observador: Observer) -> None:
        """
        Remove um observador da lista de observadores.
        
        Args:
            observador: Observador a ser removido
        """
        if observador in self._observadores:
            self._observadores.remove(observador)
    
    def _notificar_observadores(self, status_anterior: str, status_novo: str) -> None:
        """
        Notifica todos os observadores registrados sobre a mudança de status.
        
        Args:
            status_anterior: Status anterior do pedido
            status_novo: Novo status do pedido
        """
        for observador in self._observadores:
            observador.update(self, status_anterior, status_novo)
    
    def __str__(self) -> str:
        produtos_str = "\n  ".join(str(p) for p in self.produtos)
        return (f"Pedido #{self.id} - Cliente: {self.cliente}\n"
                f"Status: {self.status}\n"
                f"Produtos:\n  {produtos_str}\n"
                f"Total: R${self.calcular_total():.2f}")


# ============================================
# 5. DEMONSTRAÇÃO DO SISTEMA
# ============================================

if __name__ == "__main__":
    print("=" * 60)
    print("SISTEMA DE GERENCIAMENTO DE PEDIDOS COM PADRÃO OBSERVER")
    print("=" * 60)
    print()
    
    # 1. Cadastro de produtos
    print("1. CADASTRANDO PRODUTOS:")
    print("-" * 30)
    
    produto1 = Produto("Notebook Dell Inspiron", 3599.90)
    produto2 = Produto("Mouse Wireless Logitech", 129.90)
    produto3 = Produto("Teclado Mecânico Redragon", 289.90)
    produto4 = Produto("Monitor LED 24\" Samsung", 899.90)
    
    print(f"Produto 1: {produto1}")
    print(f"Produto 2: {produto2}")
    print(f"Produto 3: {produto3}")
    print(f"Produto 4: {produto4}")
    print()
    
    # 2. Criação de um pedido
    print("2. CRIANDO UM PEDIDO:")
    print("-" * 30)
    
    pedido = Pedido("João Silva")
    pedido.adicionar_produto(produto1)
    pedido.adicionar_produto(produto2)
    pedido.adicionar_produto(produto3)
    
    print(pedido)
    print()
    
    # 3. Registrando observadores
    print("3. REGISTRANDO OBSERVADORES:")
    print("-" * 30)
    
    email_observer = EmailObserver()
    log_observer = LogObserver()
    tela_observer = TelaObserver()
    
    pedido.adicionar_observador(email_observer)
    pedido.adicionar_observador(log_observer)
    pedido.adicionar_observador(tela_observer)
    
    print("Observadores registrados: E-mail, Log e Interface")
    print()
    
    # 4. Simulando mudanças de status
    print("4. SIMULANDO MUDANÇAS DE STATUS:")
    print("=" * 60)
    
    print("\n>>> Alterando status para 'Pago':")
    print("*" * 50)
    pedido.status = Pedido.STATUS_PAGO
    
    print("\n>>> Alterando status para 'Enviado':")
    print("*" * 50)
    pedido.status = Pedido.STATUS_ENVIADO
    
    print("\n>>> Adicionando um produto extra e alterando status:")
    print("*" * 50)
    pedido.adicionar_produto(produto4)
    pedido.status = Pedido.STATUS_ENTREGUE
    
    print("\n>>> Tentando alterar para o mesmo status (não deve notificar):")
    print("*" * 50)
    pedido.status = Pedido.STATUS_ENTREGUE  # Não deve notificar
    
    print("\n>>> Alterando status para 'Cancelado':")
    print("*" * 50)
    pedido.status = Pedido.STATUS_CANCELADO
    
    print("\n" + "=" * 60)
    print("DEMONSTRAÇÃO CONCLUÍDA!")
    print("=" * 60)

    # ============================================
# NOVOS OBSERVADORES (ADICIONE ESTAS CLASSES NO FINAL DO observer.py)
# ============================================

class KitchenObserver(Observer):
    """Observador para notificação da cozinha/produção."""
    
    def update(self, pedido: 'Pedido', status_anterior: str, status_novo: str) -> None:
        """Notifica a cozinha quando o pedido está pronto para preparo."""
        if status_novo in ["Pago", "Em Preparo"]:
            print(f"[COZINHA] 🍳 Pedido #{pedido.id} enviado para preparação")
            print(f"  Cliente: {pedido.cliente}")
            print(f"  Itens: {len(pedido.produtos)} produto(s)")
            print(f"  Status: {status_novo}")
            print(f"  Hora: {datetime.now().strftime('%H:%M:%S')}")
            print("-" * 50)


class AnalyticsObserver(Observer):
    """Observador para análise de dados e métricas."""
    
    def update(self, pedido: 'Pedido', status_anterior: str, status_novo: str) -> None:
        """Registra métricas para análise de desempenho."""
        print(f"[ANALYTICS] 📊 Métrica registrada: Pedido #{pedido.id}")
        print(f"  Status: {status_anterior} → {status_novo}")
        print(f"  Cliente: {pedido.cliente}")
        print(f"  Valor: R${pedido.calcular_total():.2f}")
        print(f"  Timestamp: {datetime.now().isoformat()}")
        print("-" * 50)