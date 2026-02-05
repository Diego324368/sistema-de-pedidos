from abc import ABC, abstractmethod
from typing import List, Dict, Any
from datetime import datetime

# ============================================
# 0. INTERFACE DO SUBJECT (PADRÃO OBSERVER)
# ============================================

class Subject(ABC):
    """Interface abstrata para todos os subjects (observáveis)."""
    
    @abstractmethod
    def adicionar_observador(self, observador: 'Observer') -> None:
        """Adiciona um observador à lista."""
        pass
    
    @abstractmethod
    def remover_observador(self, observador: 'Observer') -> None:
        """Remove um observador da lista."""
        pass
    
    @abstractmethod
    def notificar_observadores(self, *args, **kwargs) -> None:
        """Notifica todos os observadores registrados."""
        pass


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
# 2. CLASSE PRODUTO (AGORA DEFINIDA ANTES DE PEDIDO)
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
# 3. CLASSE PEDIDO (SUBJECT)
# ============================================

class Pedido(Subject):  # ALTERAÇÃO AQUI: Agora herda de Subject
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
        self._observadores: List['Observer'] = []
    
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
            self.notificar_observadores(status_anterior, novo_status)
    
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
    
    # ============================================
    # IMPLEMENTAÇÃO DA INTERFACE SUBJECT
    # ============================================
    
    def adicionar_observador(self, observador: 'Observer') -> None:
        """
        Adiciona um observador à lista de observadores.
        
        Args:
            observador: Observador a ser adicionado
        """
        if observador not in self._observadores:
            self._observadores.append(observador)
    
    def remover_observador(self, observador: 'Observer') -> None:
        """
        Remove um observador da lista de observadores.
        
        Args:
            observador: Observador a ser removido
        """
        if observador in self._observadores:
            self._observadores.remove(observador)
    
    def notificar_observadores(self, status_anterior: str, status_novo: str) -> None:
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
# 4. OBSERVADORES CONCRETOS
# ============================================

class EmailObserver(Observer):
    """Observador que simula o envio de notificações por e-mail."""
    
    def update(self, pedido: Pedido, status_anterior: str, status_novo: str) -> None:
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
    
    def update(self, pedido: Pedido, status_anterior: str, status_novo: str) -> None:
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
    
    def update(self, pedido: Pedido, status_anterior: str, status_novo: str) -> None:
        """Exibe uma notificação na interface gráfica do sistema."""
        print("[INTERFACE] Notificação exibida na tela:")
        print(f"  ⚡ Status do Pedido #{pedido.id} Atualizado!")
        print(f"  📋 Status: {status_anterior} → {status_novo}")
        print(f"  👤 Cliente: {pedido.cliente}")
        print(f"  📦 Itens: {len(pedido.produtos)} produto(s)")
        print(f"  💰 Valor Total: R${pedido.calcular_total():.2f}")
        print("-" * 50)


class KitchenObserver(Observer):
    """Observador para notificação da cozinha/produção."""
    
    def update(self, pedido: Pedido, status_anterior: str, status_novo: str) -> None:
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
    
    def update(self, pedido: Pedido, status_anterior: str, status_novo: str) -> None:
        """Registra métricas para análise de desempenho."""
        print(f"[ANALYTICS] 📊 Métrica registrada: Pedido #{pedido.id}")
        print(f"  Status: {status_anterior} → {status_novo}")
        print(f"  Cliente: {pedido.cliente}")
        print(f"  Valor: R${pedido.calcular_total():.2f}")
        print(f"  Timestamp: {datetime.now().isoformat()}")
        print("-" * 50)


# ============================================
# 5. DEMONSTRAÇÃO DO SISTEMA (opcional)
# ============================================

if __name__ == "__main__":
    print("=" * 60)
    print("SISTEMA DE GERENCIAMENTO DE PEDIDOS COM PADRÃO OBSERVER")
    print("VERSÃO 100% CONFORME COM INTERFACE SUBJECT")
    print("=" * 60)
    
    # Teste rápido para verificar que tudo funciona
    produto1 = Produto("Notebook Dell Inspiron", 3599.90)
    pedido = Pedido("Maria Santos")
    pedido.adicionar_produto(produto1)
    
    # Adicionar observadores
    pedido.adicionar_observador(EmailObserver())
    pedido.adicionar_observador(LogObserver())
    
    print(f"\nPedido criado: #{pedido.id}")
    print(f"Status inicial: {pedido.status}")
    
    print("\n>>> Alterando status para 'Pago' (deve notificar):")
    pedido.status = Pedido.STATUS_PAGO
    
    print("\n>>> Verificando herança do Subject:")
    print(f"    Pedido é uma instância de Subject? {isinstance(pedido, Subject)}")
    print(f"    Pedido é uma instância de Observer? {isinstance(pedido, Observer)}")
    
    print("\n" + "=" * 60)
    print("TESTE CONCLUÍDO - PADRÃO OBSERVER 100% IMPLEMENTADO")
    print("=" * 60)