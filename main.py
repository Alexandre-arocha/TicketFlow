import sys
import uuid
import os
import json
import hashlib
from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict
from dataclasses import dataclass, asdict, field

# Models (merged from models.py)
class PrioridadeEnum(Enum):
    BAIXA = 1
    MEDIA = 2
    ALTA = 3
    CRITICA = 4

    def __str__(self):
        return self.name.replace('_', ' ')


class StatusEnum(Enum):
    ABERTO = "aberto"
    EM_ANDAMENTO = "em_andamento"
    PAUSADO = "pausado"
    RESOLVIDO = "resolvido"
    FECHADO = "fechado"
    REABERTO = "reaberto"

    def __str__(self):
        return self.value.replace('_', ' ').title()


@dataclass
class HistoricoAlteracao:
    data: str
    usuario: str
    campo: str
    valor_anterior: Optional[str]
    valor_novo: str
    descricao: str

    def to_dict(self):
        return asdict(self)


@dataclass
class Comentario:
    id: str
    data: str
    usuario: str
    conteudo: str
    atualizado_em: Optional[str] = None

    def to_dict(self):
        return asdict(self)


@dataclass
class User:
    username: str
    password_hash: str
    role: str = "user"  # 'admin' or 'user'
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        return asdict(self)


class UserManager:
    def __init__(self, arquivo_usuarios: str = "users.json"):
        self.arquivo_usuarios = arquivo_usuarios
        self._inicializar_arquivo()
        self.users: Dict[str, User] = self._carregar_usuarios_dict()
        # garantir usuário admin padrão
        if "admin" not in self.users:
            self.create_user("admin", "adim", role="admin")

    def _inicializar_arquivo(self):
        if not os.path.exists(self.arquivo_usuarios):
            with open(self.arquivo_usuarios, 'w', encoding='utf-8') as f:
                json.dump({"users": []}, f, ensure_ascii=False, indent=2)

    def _carregar_usuarios_dict(self) -> Dict[str, User]:
        try:
            with open(self.arquivo_usuarios, 'r', encoding='utf-8') as f:
                data = json.load(f)
            users = {}
            for u in data.get("users", []):
                user = User(username=u.get("username"), password_hash=u.get("password_hash"), role=u.get("role", "user"), created_at=u.get("created_at"))
                users[user.username] = user
            return users
        except Exception:
            return {}

    def _salvar_usuarios(self):
        data = {"users": [u.to_dict() for u in self.users.values()]}
        with open(self.arquivo_usuarios, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    def create_user(self, username: str, password: str, role: str = "user") -> bool:
        username = username.strip()
        if not username or username in self.users:
            return False
        ph = self._hash_password(password)
        user = User(username=username, password_hash=ph, role=role)
        self.users[username] = user
        self._salvar_usuarios()
        return True

    def authenticate(self, username: str, password: str) -> Optional[User]:
        u = self.users.get(username)
        if not u:
            return None
        if u.password_hash == self._hash_password(password):
            return u
        return None

    def list_users(self) -> List[User]:
        return list(self.users.values())


@dataclass
class Ticket:
    id: str
    titulo: str
    descricao: str
    prioridade: str
    status: str = StatusEnum.ABERTO.value
    criado_em: str = field(default_factory=lambda: datetime.now().isoformat())
    atualizado_em: str = field(default_factory=lambda: datetime.now().isoformat())
    criado_por: str = "sistema"
    atribuido_a: Optional[str] = None
    categoria: Optional[str] = None
    historico: List[dict] = field(default_factory=list)
    comentarios: List[dict] = field(default_factory=list)

    def to_dict(self):
        return asdict(self)

    def to_json(self):
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)

    @staticmethod
    def from_dict(data: dict):
        return Ticket(
            id=data.get('id'),
            titulo=data.get('titulo'),
            descricao=data.get('descricao'),
            prioridade=data.get('prioridade'),
            status=data.get('status', StatusEnum.ABERTO.value),
            criado_em=data.get('criado_em', datetime.now().isoformat()),
            atualizado_em=data.get('atualizado_em', datetime.now().isoformat()),
            criado_por=data.get('criado_por', 'sistema'),
            atribuido_a=data.get('atribuido_a'),
            categoria=data.get('categoria'),
            historico=data.get('historico', []),
            comentarios=data.get('comentarios', [])
        )


# Data manager (merged from gerenciador_dados.py)
class GerenciadorDados:
    def __init__(self, arquivo_dados: str = "tickets.json"):
        self.arquivo_dados = arquivo_dados
        self._inicializar_arquivo()

    def _inicializar_arquivo(self):
        if not os.path.exists(self.arquivo_dados):
            with open(self.arquivo_dados, 'w', encoding='utf-8') as f:
                json.dump({"tickets": []}, f, ensure_ascii=False, indent=2)

    def salvar_ticket(self, ticket: Ticket) -> bool:
        try:
            dados = self._carregar_dados()
            indice = None
            for i, t in enumerate(dados["tickets"]):
                if t["id"] == ticket.id:
                    indice = i
                    break
            if indice is not None:
                dados["tickets"][indice] = ticket.to_dict()
            else:
                dados["tickets"].append(ticket.to_dict())
            self._salvar_dados(dados)
            return True
        except Exception as e:
            print(f"Erro ao salvar ticket: {e}")
            return False

    def obter_ticket(self, ticket_id: str) -> Optional[Ticket]:
        try:
            dados = self._carregar_dados()
            for t in dados["tickets"]:
                if t["id"] == ticket_id:
                    return Ticket.from_dict(t)
            return None
        except Exception as e:
            print(f"Erro ao obter ticket: {e}")
            return None

    def obter_todos_tickets(self) -> List[Ticket]:
        try:
            dados = self._carregar_dados()
            return [Ticket.from_dict(t) for t in dados["tickets"]]
        except Exception as e:
            print(f"Erro ao obter tickets: {e}")
            return []

    def obter_tickets_por_status(self, status: str) -> List[Ticket]:
        return [t for t in self.obter_todos_tickets() if t.status == status]

    def obter_tickets_por_prioridade(self, prioridade: str) -> List[Ticket]:
        return [t for t in self.obter_todos_tickets() if t.prioridade == prioridade]

    def obter_tickets_por_usuario(self, usuario: str) -> List[Ticket]:
        return [t for t in self.obter_todos_tickets() if t.atribuido_a == usuario]

    def deletar_ticket(self, ticket_id: str) -> bool:
        try:
            dados = self._carregar_dados()
            dados["tickets"] = [t for t in dados["tickets"] if t["id"] != ticket_id]
            self._salvar_dados(dados)
            return True
        except Exception as e:
            print(f"Erro ao deletar ticket: {e}")
            return False

    def _carregar_dados(self) -> Dict:
        with open(self.arquivo_dados, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _salvar_dados(self, dados: Dict):
        with open(self.arquivo_dados, 'w', encoding='utf-8') as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)

    def gerar_relatorio(self) -> Dict:
        tickets = self.obter_todos_tickets()
        return {
            "total_tickets": len(tickets),
            "por_status": self._contar_por_campo(tickets, "status"),
            "por_prioridade": self._contar_por_campo(tickets, "prioridade"),
            "por_usuario": self._contar_por_campo(tickets, "atribuido_a"),
            "tickets_abertos": len(self.obter_tickets_por_status(StatusEnum.ABERTO.value)),
            "tickets_criticos": len(self.obter_tickets_por_prioridade(PrioridadeEnum.CRITICA.name))
        }

    def _contar_por_campo(self, tickets: List[Ticket], campo: str) -> Dict:
        contagem = {}
        for ticket in tickets:
            valor = getattr(ticket, campo, None)
            if valor:
                contagem[valor] = contagem.get(valor, 0) + 1
        return contagem


# Business logic (merged from sistema_tickets.py)
class SistemaTickets:
    def __init__(self, arquivo_dados: str = "tickets.json"):
        self.gerenciador = GerenciadorDados(arquivo_dados)
        self.usuario_atual = "admin"

    def definir_usuario(self, usuario: str):
        self.usuario_atual = usuario

    def criar_ticket(
        self,
        titulo: str,
        descricao: str,
        prioridade: str = PrioridadeEnum.MEDIA.name,
        categoria: Optional[str] = None,
        atribuido_a: Optional[str] = None
    ) -> Ticket:
        ticket_id = str(uuid.uuid4())[:8].upper()
        ticket = Ticket(
            id=ticket_id,
            titulo=titulo,
            descricao=descricao,
            prioridade=prioridade,
            criado_por=self.usuario_atual,
            atribuido_a=atribuido_a,
            categoria=categoria
        )
        self._adicionar_historico(
            ticket,
            "status",
            None,
            StatusEnum.ABERTO.value,
            f"Ticket criado com título: {titulo}"
        )
        self.gerenciador.salvar_ticket(ticket)
        print(f"✓ Ticket criado com sucesso: {ticket_id}")
        return ticket

    def atualizar_status(self, ticket_id: str, novo_status: str) -> bool:
        ticket = self.gerenciador.obter_ticket(ticket_id)
        if not ticket:
            print(f"✗ Ticket {ticket_id} não encontrado")
            return False
        status_anterior = ticket.status
        ticket.status = novo_status
        ticket.atualizado_em = datetime.now().isoformat()
        self._adicionar_historico(
            ticket,
            "status",
            status_anterior,
            novo_status,
            f"Status alterado de {status_anterior} para {novo_status}"
        )
        self.gerenciador.salvar_ticket(ticket)
        print(f"✓ Status do ticket {ticket_id} atualizado para: {novo_status}")
        return True

    def atualizar_prioridade(self, ticket_id: str, nova_prioridade: str) -> bool:
        ticket = self.gerenciador.obter_ticket(ticket_id)
        if not ticket:
            print(f"✗ Ticket {ticket_id} não encontrado")
            return False
        prioridade_anterior = ticket.prioridade
        ticket.prioridade = nova_prioridade
        ticket.atualizado_em = datetime.now().isoformat()
        self._adicionar_historico(
            ticket,
            "prioridade",
            prioridade_anterior,
            nova_prioridade,
            f"Prioridade alterada de {prioridade_anterior} para {nova_prioridade}"
        )
        self.gerenciador.salvar_ticket(ticket)
        print(f"✓ Prioridade do ticket {ticket_id} atualizada para: {nova_prioridade}")
        return True

    def atribuir_ticket(self, ticket_id: str, usuario: str) -> bool:
        ticket = self.gerenciador.obter_ticket(ticket_id)
        if not ticket:
            print(f"✗ Ticket {ticket_id} não encontrado")
            return False
        usuario_anterior = ticket.atribuido_a or "não atribuído"
        ticket.atribuido_a = usuario
        ticket.atualizado_em = datetime.now().isoformat()
        self._adicionar_historico(
            ticket,
            "atribuido_a",
            usuario_anterior,
            usuario,
            f"Ticket atribuído para {usuario}"
        )
        self.gerenciador.salvar_ticket(ticket)
        print(f"✓ Ticket {ticket_id} atribuído para: {usuario}")
        return True

    def adicionar_comentario(self, ticket_id: str, conteudo: str) -> bool:
        ticket = self.gerenciador.obter_ticket(ticket_id)
        if not ticket:
            print(f"✗ Ticket {ticket_id} não encontrado")
            return False
        comentario_id = str(uuid.uuid4())[:8]
        comentario = {
            "id": comentario_id,
            "data": datetime.now().isoformat(),
            "usuario": self.usuario_atual,
            "conteudo": conteudo,
            "atualizado_em": None
        }
        ticket.comentarios.append(comentario)
        ticket.atualizado_em = datetime.now().isoformat()
        self._adicionar_historico(
            ticket,
            "comentario",
            None,
            comentario_id,
            f"Comentário adicionado por {self.usuario_atual}"
        )
        self.gerenciador.salvar_ticket(ticket)
        print(f"✓ Comentário adicionado ao ticket {ticket_id}")
        return True

    def obter_historico(self, ticket_id: str) -> List[dict]:
        ticket = self.gerenciador.obter_ticket(ticket_id)
        if not ticket:
            print(f"✗ Ticket {ticket_id} não encontrado")
            return []
        return ticket.historico

    def visualizar_ticket(self, ticket_id: str) -> Optional[str]:
        ticket = self.gerenciador.obter_ticket(ticket_id)
        if not ticket:
            return f"✗ Ticket {ticket_id} não encontrado"
        info = f"""
╔══════════════════════════════════════════════════════════════╗
║                      DETALHES DO TICKET                      ║
╠══════════════════════════════════════════════════════════════╣
║ ID: {ticket.id}
║ Título: {ticket.titulo}
║ Descrição: {ticket.descricao}
║ Status: {ticket.status}
║ Prioridade: {ticket.prioridade}
║ Categoria: {ticket.categoria or 'N/A'}
║ Criado por: {ticket.criado_por}
║ Criado em: {ticket.criado_em}
║ Atribuído a: {ticket.atribuido_a or 'Não atribuído'}
║ Atualizado em: {ticket.atualizado_em}
╠══════════════════════════════════════════════════════════════╣
║                      COMENTÁRIOS                             ║
╠══════════════════════════════════════════════════════════════╣"""
        if ticket.comentarios:
            for com in ticket.comentarios:
                info += f"\n║ [{com['usuario']}] {com['data']}: {com['conteudo']}"
        else:
            info += "\n║ Nenhum comentário"
        info += """
╠══════════════════════════════════════════════════════════════╣
║                      HISTÓRICO                               ║
╠══════════════════════════════════════════════════════════════╣"""
        if ticket.historico:
            for hist in ticket.historico:
                info += f"\n║ [{hist['data']}] {hist['descricao']}"
        else:
            info += "\n║ Sem histórico"
        info += "\n╚══════════════════════════════════════════════════════════════╝"
        return info

    def listar_tickets(
        self,
        status: Optional[str] = None,
        prioridade: Optional[str] = None,
        usuario: Optional[str] = None
    ) -> List[Ticket]:
        tickets = self.gerenciador.obter_todos_tickets()
        if status:
            tickets = [t for t in tickets if t.status == status]
        if prioridade:
            tickets = [t for t in tickets if t.prioridade == prioridade]
        if usuario:
            tickets = [t for t in tickets if t.atribuido_a == usuario]
        return tickets

    def _adicionar_historico(
        self,
        ticket: Ticket,
        campo: str,
        valor_anterior: Optional[str],
        valor_novo: str,
        descricao: str
    ):
        historico_entrada = {
            "data": datetime.now().isoformat(),
            "usuario": self.usuario_atual,
            "campo": campo,
            "valor_anterior": valor_anterior,
            "valor_novo": valor_novo,
            "descricao": descricao
        }
        ticket.historico.append(historico_entrada)

    def obter_estatisticas(self) -> Dict:
        return self.gerenciador.gerar_relatorio()

    def gerar_relatorio_completo(self) -> str:
        stats = self.obter_estatisticas()
        relatorio = """
╔════════════════════════════════════════════════════════════════════╗
║                   RELATÓRIO DO SISTEMA DE TICKETS                  ║
╠════════════════════════════════════════════════════════════════════╣
║ RESUMO GERAL
╠════════════════════════════════════════════════════════════════════╣"""
        relatorio += f"\n║ Total de Tickets: {stats['total_tickets']}"
        relatorio += f"\n║ Tickets Abertos: {stats['tickets_abertos']}"
        relatorio += f"\n║ Tickets Críticos: {stats['tickets_criticos']}"
        relatorio += "\n╠════════════════════════════════════════════════════════════════════╣"
        relatorio += "\n║ POR STATUS"
        relatorio += "\n╠════════════════════════════════════════════════════════════════════╣"
        for status, count in stats['por_status'].items():
            relatorio += f"\n║ {status}: {count}"
        relatorio += "\n╠════════════════════════════════════════════════════════════════════╣"
        relatorio += "\n║ POR PRIORIDADE"
        relatorio += "\n╠════════════════════════════════════════════════════════════════════╣"
        for prioridade, count in stats['por_prioridade'].items():
            relatorio += f"\n║ {prioridade}: {count}"
        relatorio += "\n╠════════════════════════════════════════════════════════════════════╣"
        relatorio += "\n║ POR USUÁRIO"
        relatorio += "\n╠════════════════════════════════════════════════════════════════════╣"
        for usuario, count in stats['por_usuario'].items():
            relatorio += f"\n║ {usuario}: {count}"
        relatorio += "\n╚════════════════════════════════════════════════════════════════════╝"
        return relatorio


# =============================================================================
# DESIGN SYSTEM — tokens de design, temas e estilos ttk
# =============================================================================
# A interface gráfica usa tkinter, importado de forma preguiçosa (lazy) dentro
# das funções/métodos. Assim o núcleo (modelos, persistência, lógica e CLI)
# continua funcionando mesmo em ambientes sem tkinter ou sem display gráfico.

THEMES = {
    "claro": {
        "nome": "Claro",
        "bg": "#f4f6fb",
        "surface": "#ffffff",
        "surface_alt": "#eef1f7",
        "border": "#d8dee9",
        "text": "#1f2933",
        "text_muted": "#6b7280",
        "primary": "#2563eb",
        "primary_hover": "#1d4ed8",
        "on_primary": "#ffffff",
        "sidebar": "#1f2a44",
        "sidebar_text": "#e6eaf2",
        "success": "#16a34a",
        "warning": "#d97706",
        "danger": "#dc2626",
        "info": "#0891b2",
        "selection": "#dbeafe",
    },
    "escuro": {
        "nome": "Escuro",
        "bg": "#0f172a",
        "surface": "#1e293b",
        "surface_alt": "#243044",
        "border": "#334155",
        "text": "#e2e8f0",
        "text_muted": "#94a3b8",
        "primary": "#3b82f6",
        "primary_hover": "#2563eb",
        "on_primary": "#ffffff",
        "sidebar": "#0b1220",
        "sidebar_text": "#cbd5e1",
        "success": "#22c55e",
        "warning": "#f59e0b",
        "danger": "#ef4444",
        "info": "#06b6d4",
        "selection": "#1e3a8a",
    },
}

FONT_FAMILY = "Helvetica"
FONTS = {
    "h1": (FONT_FAMILY, 18, "bold"),
    "h2": (FONT_FAMILY, 13, "bold"),
    "body": (FONT_FAMILY, 10),
    "body_bold": (FONT_FAMILY, 10, "bold"),
    "small": (FONT_FAMILY, 9),
    "stat": (FONT_FAMILY, 22, "bold"),
    "mono": ("Courier New", 10),
}

# escala de espaçamento (múltiplos de 4px)
SP = {"xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24}

# tons semânticos por status e prioridade (mapeiam para um token de cor do tema)
STATUS_TONE = {
    "aberto": "danger",
    "reaberto": "danger",
    "em_andamento": "info",
    "pausado": "warning",
    "resolvido": "success",
    "fechado": "text_muted",
}
PRIORIDADE_TONE = {
    "CRITICA": "danger",
    "ALTA": "warning",
    "MEDIA": "info",
    "BAIXA": "success",
}
STATUS_ICON = {
    "aberto": "🔴", "em_andamento": "🟡", "pausado": "⏸️",
    "resolvido": "✅", "fechado": "⬛", "reaberto": "🔄",
}
PRIORIDADE_ICON = {
    "CRITICA": "🔥", "ALTA": "⚠️", "MEDIA": "📌", "BAIXA": "💤",
}


def aplicar_tema(root, theme_name="claro"):
    """Configura ttk.Style com os tokens do tema escolhido e devolve a paleta.

    Importa tkinter de forma preguiçosa. ``theme_name`` deve ser uma chave de
    ``THEMES`` (ex.: ``"claro"`` ou ``"escuro"``).
    """
    from tkinter import ttk

    palette = THEMES.get(theme_name, THEMES["claro"])
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    root.configure(bg=palette["bg"])

    style.configure("TFrame", background=palette["bg"])
    style.configure("Surface.TFrame", background=palette["surface"])
    style.configure("Card.TFrame", background=palette["surface"], relief="flat")
    style.configure("Sidebar.TFrame", background=palette["sidebar"])
    style.configure("Header.TFrame", background=palette["sidebar"])

    style.configure("TLabel", background=palette["bg"], foreground=palette["text"], font=FONTS["body"])
    style.configure("Surface.TLabel", background=palette["surface"], foreground=palette["text"], font=FONTS["body"])
    style.configure("Muted.TLabel", background=palette["surface"], foreground=palette["text_muted"], font=FONTS["small"])
    style.configure("Title.TLabel", background=palette["sidebar"], foreground="#ffffff", font=FONTS["h1"])
    style.configure("Subtitle.TLabel", background=palette["surface"], foreground=palette["text"], font=FONTS["h2"])
    style.configure("Stat.TLabel", background=palette["surface"], foreground=palette["text"], font=FONTS["stat"])
    style.configure("StatCap.TLabel", background=palette["surface"], foreground=palette["text_muted"], font=FONTS["small"])
    style.configure("HeaderUser.TLabel", background=palette["sidebar"], foreground=palette["sidebar_text"], font=FONTS["body"])

    def _btn(name, bg, hover, fg="#ffffff"):
        style.configure(name, background=bg, foreground=fg, font=FONTS["body_bold"],
                        borderwidth=0, focuscolor=bg, padding=(SP["md"], SP["sm"]))
        style.map(name, background=[("active", hover), ("pressed", hover)],
                  foreground=[("disabled", palette["text_muted"])])

    _btn("Primary.TButton", palette["primary"], palette["primary_hover"])
    _btn("Success.TButton", palette["success"], palette["success"])
    _btn("Danger.TButton", palette["danger"], palette["danger"])
    _btn("Warning.TButton", palette["warning"], palette["warning"])
    style.configure("Ghost.TButton", background=palette["surface_alt"], foreground=palette["text"],
                    font=FONTS["body_bold"], borderwidth=0, padding=(SP["md"], SP["sm"]))
    style.map("Ghost.TButton", background=[("active", palette["border"])])

    style.configure("TEntry", fieldbackground=palette["surface"], foreground=palette["text"],
                    bordercolor=palette["border"], insertcolor=palette["text"], padding=SP["xs"])
    style.configure("TCombobox", fieldbackground=palette["surface"], background=palette["surface"],
                    foreground=palette["text"], arrowcolor=palette["text"], padding=SP["xs"])
    style.configure("TSeparator", background=palette["border"])

    style.configure("Treeview", background=palette["surface"], fieldbackground=palette["surface"],
                    foreground=palette["text"], rowheight=30, borderwidth=0, font=FONTS["body"])
    style.map("Treeview", background=[("selected", palette["selection"])],
              foreground=[("selected", palette["text"])])
    style.configure("Treeview.Heading", background=palette["surface_alt"], foreground=palette["text_muted"],
                    font=FONTS["small"], relief="flat", padding=SP["sm"])
    style.map("Treeview.Heading", background=[("active", palette["border"])])

    return palette


def _fmt_data(valor):
    """Formata uma data ISO para ``dd/mm/AAAA HH:MM`` (com tolerância a erros)."""
    try:
        return datetime.fromisoformat(valor).strftime("%d/%m/%Y %H:%M")
    except Exception:
        return valor or "—"


class InterfaceGUI:
    """Interface gráfica moderna baseada em ttk e no design system do TicketFlow."""

    def __init__(self, theme_name="claro"):
        import tkinter as tk
        from tkinter import ttk
        self.tk = tk
        self.ttk = ttk
        self.sistema = SistemaTickets()
        self.theme_name = theme_name
        self.root = tk.Tk()
        self.root.title("TicketFlow — Gerenciador de Chamados")
        self.root.geometry("1180x720")
        self.root.minsize(960, 600)
        self.usuario_var = tk.StringVar(value=self.sistema.usuario_atual)
        self.search_var = tk.StringVar()
        self.status_filter = tk.StringVar(value="Todos")
        self.prioridade_filter = tk.StringVar(value="Todas")
        self.palette = aplicar_tema(self.root, self.theme_name)
        self._build_ui()
        self.search_var.trace_add("write", lambda *a: self._refresh())
        self._refresh()

    # ----------------------------------------------------------------- UI
    def _build_ui(self):
        tk, ttk = self.tk, self.ttk
        p = self.palette
        for w in self.root.winfo_children():
            w.destroy()

        header = ttk.Frame(self.root, style="Header.TFrame", padding=(SP["lg"], SP["md"]))
        header.pack(side="top", fill="x")
        ttk.Label(header, text="🎫 TicketFlow", style="Title.TLabel").pack(side="left")
        ttk.Button(header, text=("🌙 Tema escuro" if self.theme_name == "claro" else "☀️ Tema claro"),
                   style="Ghost.TButton", command=self._toggle_tema).pack(side="right")
        self.user_badge = ttk.Label(header, text=f"👤 {self.sistema.usuario_atual}", style="HeaderUser.TLabel")
        self.user_badge.pack(side="right", padx=SP["md"])

        body = ttk.Frame(self.root, style="TFrame", padding=SP["md"])
        body.pack(fill="both", expand=True)

        # barra de estatísticas
        stats_bar = ttk.Frame(body, style="TFrame")
        stats_bar.pack(fill="x", pady=(0, SP["md"]))
        self.stat_labels = {}
        for key, cap in [("total", "Total"), ("abertos", "Abertos"),
                         ("andamento", "Em andamento"), ("criticos", "Críticos")]:
            card = ttk.Frame(stats_bar, style="Card.TFrame", padding=SP["md"])
            card.pack(side="left", fill="x", expand=True, padx=(0, SP["sm"]))
            val = ttk.Label(card, text="0", style="Stat.TLabel")
            val.pack(anchor="w")
            ttk.Label(card, text=cap, style="StatCap.TLabel").pack(anchor="w")
            self.stat_labels[key] = val

        content = ttk.Frame(body, style="TFrame")
        content.pack(fill="both", expand=True)

        # sidebar de filtros e ações
        sidebar = ttk.Frame(content, style="Card.TFrame", padding=SP["md"])
        sidebar.pack(side="left", fill="y")
        sidebar.configure(width=240)

        ttk.Label(sidebar, text="Usuário atual", style="Muted.TLabel").pack(anchor="w")
        user_row = ttk.Frame(sidebar, style="Card.TFrame")
        user_row.pack(fill="x", pady=(SP["xs"], SP["md"]))
        ttk.Entry(user_row, textvariable=self.usuario_var, width=14).pack(side="left", fill="x", expand=True)
        ttk.Button(user_row, text="OK", style="Success.TButton", command=self._definir_usuario,
                   width=3).pack(side="left", padx=(SP["xs"], 0))

        ttk.Label(sidebar, text="Pesquisar", style="Muted.TLabel").pack(anchor="w")
        ttk.Entry(sidebar, textvariable=self.search_var).pack(fill="x", pady=(SP["xs"], SP["md"]))

        ttk.Label(sidebar, text="Status", style="Muted.TLabel").pack(anchor="w")
        status_vals = ["Todos"] + [s.value.replace("_", " ").title() for s in StatusEnum]
        cb1 = ttk.Combobox(sidebar, textvariable=self.status_filter, values=status_vals, state="readonly")
        cb1.pack(fill="x", pady=(SP["xs"], SP["md"]))
        cb1.bind("<<ComboboxSelected>>", lambda e: self._refresh())

        ttk.Label(sidebar, text="Prioridade", style="Muted.TLabel").pack(anchor="w")
        prio_vals = ["Todas"] + [pr.name for pr in PrioridadeEnum]
        cb2 = ttk.Combobox(sidebar, textvariable=self.prioridade_filter, values=prio_vals, state="readonly")
        cb2.pack(fill="x", pady=(SP["xs"], SP["md"]))
        cb2.bind("<<ComboboxSelected>>", lambda e: self._refresh())

        ttk.Separator(sidebar).pack(fill="x", pady=SP["sm"])
        ttk.Button(sidebar, text="➕  Novo chamado", style="Primary.TButton",
                   command=self._novo_ticket).pack(fill="x", pady=SP["xs"])
        ttk.Button(sidebar, text="📋  Relatório", style="Ghost.TButton",
                   command=self._gerar_relatorio).pack(fill="x", pady=SP["xs"])
        ttk.Button(sidebar, text="🔄  Atualizar", style="Ghost.TButton",
                   command=self._refresh).pack(fill="x", pady=SP["xs"])

        # área central: lista + detalhes
        center = ttk.Frame(content, style="TFrame")
        center.pack(side="left", fill="both", expand=True, padx=(SP["md"], 0))

        list_card = ttk.Frame(center, style="Card.TFrame", padding=SP["sm"])
        list_card.pack(fill="both", expand=True)
        cols = ("id", "titulo", "status", "prioridade", "atribuido")
        self.tree = ttk.Treeview(list_card, columns=cols, show="headings", selectmode="browse")
        for c, txt, w in [("id", "ID", 90), ("titulo", "TÍTULO", 320),
                          ("status", "STATUS", 150), ("prioridade", "PRIORIDADE", 130),
                          ("atribuido", "ATRIBUÍDO", 130)]:
            self.tree.heading(c, text=txt)
            self.tree.column(c, width=w, anchor="w")
        self.tree.column("id", anchor="center")
        sb = ttk.Scrollbar(list_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", lambda e: self._visualizar())
        for tone in ("danger", "warning", "info", "success", "text_muted"):
            self.tree.tag_configure(tone, foreground=p[tone])

        detail_card = ttk.Frame(center, style="Card.TFrame", padding=SP["md"])
        detail_card.pack(fill="both", expand=True, pady=(SP["md"], 0))
        ttk.Label(detail_card, text="Detalhes do chamado", style="Subtitle.TLabel").pack(anchor="w")
        self.text = tk.Text(detail_card, height=10, wrap="word", relief="flat", bg=p["surface"],
                            fg=p["text"], font=FONTS["mono"], insertbackground=p["text"],
                            padx=SP["sm"], pady=SP["sm"])
        self.text.pack(fill="both", expand=True, pady=SP["sm"])

        actions = ttk.Frame(detail_card, style="Card.TFrame")
        actions.pack(fill="x")
        ttk.Button(actions, text="Atribuir", style="Ghost.TButton", command=self._atribuir).pack(side="left", padx=(0, SP["xs"]))
        ttk.Button(actions, text="Status", style="Primary.TButton", command=self._atualizar_status).pack(side="left", padx=SP["xs"])
        ttk.Button(actions, text="Prioridade", style="Warning.TButton", command=self._atualizar_prioridade).pack(side="left", padx=SP["xs"])
        ttk.Button(actions, text="Comentar", style="Ghost.TButton", command=self._adicionar_comentario).pack(side="left", padx=SP["xs"])
        ttk.Button(actions, text="Deletar", style="Danger.TButton", command=self._deletar_ticket).pack(side="right")

    # ----------------------------------------------------------------- dados
    def _refresh(self, *a):
        tickets = self.sistema.listar_tickets()
        q = self.search_var.get().strip().lower()
        sf = self.status_filter.get()
        pf = self.prioridade_filter.get()
        status_map = {s.value.replace("_", " ").title(): s.value for s in StatusEnum}
        if sf and sf != "Todos":
            alvo = status_map.get(sf, sf)
            tickets = [t for t in tickets if t.status == alvo]
        if pf and pf != "Todas":
            tickets = [t for t in tickets if t.prioridade == pf]
        if q:
            tickets = [t for t in tickets
                       if q in (t.titulo or "").lower() or q in (t.id or "").lower()
                       or q in (t.descricao or "").lower() or q in (t.atribuido_a or "").lower()]
        ordem = {"CRITICA": 0, "ALTA": 1, "MEDIA": 2, "BAIXA": 3}
        tickets.sort(key=lambda t: ordem.get(t.prioridade, 9))

        self.tree.delete(*self.tree.get_children())
        for t in tickets:
            tone = PRIORIDADE_TONE.get(t.prioridade, "info")
            st_txt = f"{STATUS_ICON.get(t.status, '•')} {t.status.replace('_', ' ').title()}"
            pr_txt = f"{PRIORIDADE_ICON.get(t.prioridade, '•')} {t.prioridade.title()}"
            self.tree.insert("", "end", iid=t.id,
                             values=(t.id, t.titulo, st_txt, pr_txt, t.atribuido_a or "—"),
                             tags=(tone,))

        stats = self.sistema.obter_estatisticas()
        self.stat_labels["total"].config(text=str(stats["total_tickets"]))
        self.stat_labels["abertos"].config(text=str(stats["tickets_abertos"]))
        self.stat_labels["andamento"].config(text=str(stats["por_status"].get("em_andamento", 0)))
        self.stat_labels["criticos"].config(text=str(stats["tickets_criticos"]))

    def _selected_id(self, warn=True):
        sel = self.tree.selection()
        if not sel:
            if warn:
                from tkinter import messagebox
                messagebox.showwarning("Seleção", "Selecione um chamado na lista.", parent=self.root)
            return None
        return sel[0]

    def _select(self, tid):
        if tid and self.tree.exists(tid):
            self.tree.selection_set(tid)
            self.tree.see(tid)

    # ----------------------------------------------------------------- ações
    def _novo_ticket(self):
        tk, ttk = self.tk, self.ttk
        p = self.palette
        w = tk.Toplevel(self.root)
        w.title("Novo chamado")
        w.geometry("520x580")
        w.configure(bg=p["surface"])
        w.transient(self.root)
        frm = ttk.Frame(w, style="Card.TFrame", padding=SP["lg"])
        frm.pack(fill="both", expand=True)
        ttk.Label(frm, text="Abrir novo chamado", style="Subtitle.TLabel").pack(anchor="w", pady=(0, SP["md"]))

        ttk.Label(frm, text="Título *", style="Muted.TLabel").pack(anchor="w")
        titulo = ttk.Entry(frm)
        titulo.pack(fill="x", pady=(SP["xs"], SP["sm"]))
        ttk.Label(frm, text="Descrição *", style="Muted.TLabel").pack(anchor="w")
        desc = tk.Text(frm, height=6, wrap="word", relief="flat", bg=p["surface_alt"], fg=p["text"],
                       insertbackground=p["text"], padx=SP["sm"], pady=SP["sm"])
        desc.pack(fill="x", pady=(SP["xs"], SP["sm"]))
        ttk.Label(frm, text="Prioridade", style="Muted.TLabel").pack(anchor="w")
        prio = tk.StringVar(value=PrioridadeEnum.MEDIA.name)
        ttk.Combobox(frm, textvariable=prio, values=[x.name for x in PrioridadeEnum],
                     state="readonly").pack(fill="x", pady=(SP["xs"], SP["sm"]))
        ttk.Label(frm, text="Categoria (opcional)", style="Muted.TLabel").pack(anchor="w")
        cat = ttk.Entry(frm)
        cat.pack(fill="x", pady=(SP["xs"], SP["sm"]))
        ttk.Label(frm, text="Atribuir a (opcional)", style="Muted.TLabel").pack(anchor="w")
        atrib = ttk.Entry(frm)
        atrib.pack(fill="x", pady=(SP["xs"], SP["md"]))

        def criar():
            from tkinter import messagebox
            t = titulo.get().strip()
            d = desc.get("1.0", "end").strip()
            if not t or not d:
                messagebox.showerror("Erro", "Título e descrição são obrigatórios.", parent=w)
                return
            novo = self.sistema.criar_ticket(titulo=t, descricao=d, prioridade=prio.get(),
                                             categoria=cat.get().strip() or None,
                                             atribuido_a=atrib.get().strip() or None)
            w.destroy()
            self._refresh()
            self._select(novo.id)
            self._visualizar()

        bar = ttk.Frame(frm, style="Card.TFrame")
        bar.pack(fill="x")
        ttk.Button(bar, text="Cancelar", style="Ghost.TButton", command=w.destroy).pack(side="right", padx=(SP["xs"], 0))
        ttk.Button(bar, text="Criar chamado", style="Success.TButton", command=criar).pack(side="right")
        titulo.focus_set()

    def _visualizar(self, *a):
        tid = self._selected_id(warn=False)
        if not tid:
            return
        t = self.sistema.gerenciador.obter_ticket(tid)
        if not t:
            return
        linhas = [
            f"ID:           {t.id}",
            f"Título:       {t.titulo}",
            f"Status:       {STATUS_ICON.get(t.status, '')} {t.status.replace('_', ' ').title()}",
            f"Prioridade:   {PRIORIDADE_ICON.get(t.prioridade, '')} {t.prioridade.title()}",
            f"Categoria:    {t.categoria or '—'}",
            f"Criado por:   {t.criado_por}",
            f"Atribuído a:  {t.atribuido_a or '—'}",
            f"Criado em:    {_fmt_data(t.criado_em)}",
            f"Atualizado:   {_fmt_data(t.atualizado_em)}",
            "",
            "Descrição:",
            f"  {t.descricao}",
            "",
            f"Comentários ({len(t.comentarios)}):",
        ]
        if t.comentarios:
            for c in t.comentarios:
                linhas.append(f"  • [{c['usuario']}] {_fmt_data(c['data'])}: {c['conteudo']}")
        else:
            linhas.append("  (nenhum)")
        self.text.delete("1.0", "end")
        self.text.insert("end", "\n".join(linhas))

    def _pick(self, title, prompt, options, default=None):
        tk, ttk = self.tk, self.ttk
        p = self.palette
        win = tk.Toplevel(self.root)
        win.title(title)
        win.geometry("340x170")
        win.configure(bg=p["surface"])
        win.transient(self.root)
        win.grab_set()
        frm = ttk.Frame(win, style="Card.TFrame", padding=SP["lg"])
        frm.pack(fill="both", expand=True)
        ttk.Label(frm, text=prompt, style="Muted.TLabel").pack(anchor="w")
        var = tk.StringVar(value=default or options[0])
        ttk.Combobox(frm, textvariable=var, values=options, state="readonly").pack(fill="x", pady=SP["sm"])
        result = {"v": None}

        def ok():
            result["v"] = var.get()
            win.destroy()

        bar = ttk.Frame(frm, style="Card.TFrame")
        bar.pack(fill="x", pady=(SP["sm"], 0))
        ttk.Button(bar, text="Cancelar", style="Ghost.TButton", command=win.destroy).pack(side="right", padx=(SP["xs"], 0))
        ttk.Button(bar, text="Confirmar", style="Primary.TButton", command=ok).pack(side="right")
        self.root.wait_window(win)
        return result["v"]

    def _atribuir(self):
        from tkinter import simpledialog
        tid = self._selected_id()
        if not tid:
            return
        nome = simpledialog.askstring("Atribuir", "Nome do responsável:", parent=self.root)
        if nome and nome.strip():
            self.sistema.atribuir_ticket(tid, nome.strip())
            self._refresh()
            self._select(tid)
            self._visualizar()

    def _atualizar_status(self):
        tid = self._selected_id()
        if not tid:
            return
        novo = self._pick("Status", "Novo status:", [s.value for s in StatusEnum])
        if novo:
            self.sistema.atualizar_status(tid, novo)
            self._refresh()
            self._select(tid)
            self._visualizar()

    def _atualizar_prioridade(self):
        tid = self._selected_id()
        if not tid:
            return
        nova = self._pick("Prioridade", "Nova prioridade:", [p.name for p in PrioridadeEnum])
        if nova:
            self.sistema.atualizar_prioridade(tid, nova)
            self._refresh()
            self._select(tid)
            self._visualizar()

    def _adicionar_comentario(self):
        from tkinter import simpledialog
        tid = self._selected_id()
        if not tid:
            return
        texto = simpledialog.askstring("Comentário", "Comentário:", parent=self.root)
        if texto and texto.strip():
            self.sistema.adicionar_comentario(tid, texto.strip())
            self._refresh()
            self._select(tid)
            self._visualizar()

    def _deletar_ticket(self):
        from tkinter import messagebox
        tid = self._selected_id()
        if not tid:
            return
        if messagebox.askyesno("Confirmar", f"Deseja realmente deletar o chamado {tid}?", parent=self.root):
            self.sistema.gerenciador.deletar_ticket(tid)
            self._refresh()
            self.text.delete("1.0", "end")
            self.text.insert("end", "Chamado deletado.")

    def _gerar_relatorio(self):
        tk, ttk = self.tk, self.ttk
        p = self.palette
        w = tk.Toplevel(self.root)
        w.title("Relatório")
        w.geometry("680x520")
        w.configure(bg=p["surface"])
        w.transient(self.root)
        frm = ttk.Frame(w, style="Card.TFrame", padding=SP["md"])
        frm.pack(fill="both", expand=True)
        ttk.Label(frm, text="Relatório do sistema", style="Subtitle.TLabel").pack(anchor="w", pady=(0, SP["sm"]))
        txt = tk.Text(frm, wrap="none", relief="flat", bg=p["surface_alt"], fg=p["text"], font=FONTS["mono"])
        txt.pack(fill="both", expand=True)
        txt.insert("end", self.sistema.gerar_relatorio_completo())
        txt.configure(state="disabled")

    def _definir_usuario(self):
        nome = self.usuario_var.get().strip()
        if nome:
            self.sistema.definir_usuario(nome)
            self.user_badge.config(text=f"👤 {nome}")

    def _toggle_tema(self):
        self.theme_name = "escuro" if self.theme_name == "claro" else "claro"
        self.palette = aplicar_tema(self.root, self.theme_name)
        self._build_ui()
        self._refresh()

    def run(self):
        self.root.mainloop()


class InterfaceCLI:
    def __init__(self):
        self.sistema = SistemaTickets()
        self.usuario_atual = "admin"

    def exibir_menu_principal(self):
        print("""
╔════════════════════════════════════════════════════════════════╗
║          SISTEMA DE GERENCIAMENTO DE TICKETS                  ║
╠════════════════════════════════════════════════════════════════╣
║  1. Criar novo ticket
║  2. Listar tickets
║  3. Visualizar ticket
║  4. Atualizar status
║  5. Atualizar prioridade
║  6. Atribuir ticket
║  7. Adicionar comentário
║  8. Ver histórico
║  9. Gerar relatório
║  10. Definir usuário
║  0. Sair
╠════════════════════════════════════════════════════════════════╣
""")

    def criar_ticket_interativo(self):
        print("\n--- CRIAR NOVO TICKET ---")
        titulo = input("Título: ").strip()
        if not titulo:
            print("✗ Título não pode estar vazio")
            return
        descricao = input("Descrição: ").strip()
        if not descricao:
            print("✗ Descrição não pode estar vazia")
            return
        print("\nNíveis de Prioridade:")
        for i, p in enumerate(PrioridadeEnum, 1):
            print(f"  {i}. {p.name}")
        try:
            opcao_prioridade = int(input("Escolha a prioridade (1-4): "))
            prioridade = list(PrioridadeEnum)[opcao_prioridade - 1].name
        except (ValueError, IndexError):
            print("✗ Opção inválida. Usando prioridade MÉDIA")
            prioridade = PrioridadeEnum.MEDIA.name
        categoria = input("Categoria (opcional): ").strip() or None
        atribuido_a = input("Atribuir a (opcional): ").strip() or None
        ticket = self.sistema.criar_ticket(
            titulo=titulo,
            descricao=descricao,
            prioridade=prioridade,
            categoria=categoria,
            atribuido_a=atribuido_a
        )
        print(f"\n✓ Ticket criado: {ticket.id}")

    def listar_tickets_interativo(self):
        print("\n--- LISTAR TICKETS ---")
        print("1. Todos os tickets")
        print("2. Filtrar por status")
        print("3. Filtrar por prioridade")
        print("4. Filtrar por usuário")
        opcao = input("Escolha uma opção: ").strip()
        status_filter = None
        prioridade_filter = None
        usuario_filter = None
        if opcao == "2":
            print("\nStatus disponíveis:")
            for i, s in enumerate(StatusEnum, 1):
                print(f"  {i}. {s.value}")
            try:
                status_filter = list(StatusEnum)[int(input("Escolha o status: ")) - 1].value
            except (ValueError, IndexError):
                print("✗ Opção inválida")
                return
        elif opcao == "3":
            print("\nPrioridades disponíveis:")
            for i, p in enumerate(PrioridadeEnum, 1):
                print(f"  {i}. {p.name}")
            try:
                prioridade_filter = list(PrioridadeEnum)[int(input("Escolha a prioridade: ")) - 1].name
            except (ValueError, IndexError):
                print("✗ Opção inválida")
                return
        elif opcao == "4":
            usuario_filter = input("Nome do usuário: ").strip()
        tickets = self.sistema.listar_tickets(
            status=status_filter,
            prioridade=prioridade_filter,
            usuario=usuario_filter
        )
        if not tickets:
            print("✗ Nenhum ticket encontrado")
            return
        self._exibir_tabela_tickets(tickets)

    def _exibir_tabela_tickets(self, tickets):
        print("\n")
        print(f"{'ID':<10} {'Título':<30} {'Status':<15} {'Prioridade':<10} {'Atribuído':<15}")
        print("─" * 85)
        for ticket in tickets:
            titulo = ticket.titulo[:27] + "..." if len(ticket.titulo) > 30 else ticket.titulo
            atribuido = ticket.atribuido_a if ticket.atribuido_a else "N/A"
            print(f"{ticket.id:<10} {titulo:<30} {ticket.status:<15} {ticket.prioridade:<10} {atribuido:<15}")

    def visualizar_ticket_interativo(self):
        ticket_id = input("ID do ticket: ").strip().upper()
        info = self.sistema.visualizar_ticket(ticket_id)
        print(info)

    def atualizar_status_interativo(self):
        ticket_id = input("ID do ticket: ").strip().upper()
        print("\nStatus disponíveis:")
        for i, s in enumerate(StatusEnum, 1):
            print(f"  {i}. {s.value}")
        try:
            novo_status = list(StatusEnum)[int(input("Escolha o novo status: ")) - 1].value
            self.sistema.atualizar_status(ticket_id, novo_status)
        except (ValueError, IndexError):
            print("✗ Opção inválida")

    def atualizar_prioridade_interativo(self):
        ticket_id = input("ID do ticket: ").strip().upper()
        print("\nPrioridades disponíveis:")
        for i, p in enumerate(PrioridadeEnum, 1):
            print(f"  {i}. {p.name}")
        try:
            nova_prioridade = list(PrioridadeEnum)[int(input("Escolha a nova prioridade: ")) - 1].name
            self.sistema.atualizar_prioridade(ticket_id, nova_prioridade)
        except (ValueError, IndexError):
            print("✗ Opção inválida")

    def atribuir_ticket_interativo(self):
        ticket_id = input("ID do ticket: ").strip().upper()
        usuario = input("Nome do usuário: ").strip()
        if usuario:
            self.sistema.atribuir_ticket(ticket_id, usuario)
        else:
            print("✗ Nome do usuário não pode estar vazio")

    def adicionar_comentario_interativo(self):
        ticket_id = input("ID do ticket: ").strip().upper()
        conteudo = input("Comentário: ").strip()
        if conteudo:
            self.sistema.adicionar_comentario(ticket_id, conteudo)
        else:
            print("✗ Comentário não pode estar vazio")

    def ver_historico_interativo(self):
        ticket_id = input("ID do ticket: ").strip().upper()
        historico = self.sistema.obter_historico(ticket_id)
        if not historico:
            print("✗ Nenhum histórico encontrado")
            return
        print(f"\n--- HISTÓRICO DO TICKET {ticket_id} ---")
        for entrada in historico:
            print(f"\n[{entrada['data']}]")
            print(f"  Usuário: {entrada['usuario']}")
            print(f"  Campo: {entrada['campo']}")
            print(f"  Valor Anterior: {entrada['valor_anterior']}")
            print(f"  Valor Novo: {entrada['valor_novo']}")
            print(f"  Descrição: {entrada['descricao']}")

    def gerar_relatorio_interativo(self):
        relatorio = self.sistema.gerar_relatorio_completo()
        print(relatorio)

    def definir_usuario_interativo(self):
        novo_usuario = input("Nome do usuário: ").strip()
        if novo_usuario:
            self.sistema.definir_usuario(novo_usuario)
            self.usuario_atual = novo_usuario
            print(f"✓ Usuário alterado para: {novo_usuario}")
        else:
            print("✗ Nome do usuário não pode estar vazio")

    def executar(self):
        print("\n╔════════════════════════════════════════════════════════════════╗")
        print("║    BEM-VINDO AO SISTEMA DE GERENCIAMENTO DE TICKETS          ║")
        print("╚════════════════════════════════════════════════════════════════╝")
        while True:
            self.exibir_menu_principal()
            print(f"Usuário atual: {self.usuario_atual}\n")
            opcao = input("Escolha uma opção: ").strip()
            if opcao == "1":
                self.criar_ticket_interativo()
            elif opcao == "2":
                self.listar_tickets_interativo()
            elif opcao == "3":
                self.visualizar_ticket_interativo()
            elif opcao == "4":
                self.atualizar_status_interativo()
            elif opcao == "5":
                self.atualizar_prioridade_interativo()
            elif opcao == "6":
                self.atribuir_ticket_interativo()
            elif opcao == "7":
                self.adicionar_comentario_interativo()
            elif opcao == "8":
                self.ver_historico_interativo()
            elif opcao == "9":
                self.gerar_relatorio_interativo()
            elif opcao == "10":
                self.definir_usuario_interativo()
            elif opcao == "0":
                print("\n✓ Até logo!")
                break
            else:
                print("✗ Opção inválida. Tente novamente.")
            input("\nPressione ENTER para continuar...")


def executar_demo():
    """Executa uma demonstração do sistema"""
    print("\n╔════════════════════════════════════════════════════════════════╗")
    print("║           DEMONSTRAÇÃO - SISTEMA DE TICKETS                   ║")
    print("╚════════════════════════════════════════════════════════════════╝\n")
    sistema = SistemaTickets()
    print("📋 Criando tickets de exemplo...\n")
    sistema.definir_usuario("João Silva")
    ticket1 = sistema.criar_ticket(
        titulo="Erro na tela de login",
        descricao="Usuários relatando erro ao fazer login com redes sociais",
        prioridade=PrioridadeEnum.ALTA.name,
        categoria="Bug",
        atribuido_a="Maria Santos"
    )
    sistema.definir_usuario("Pedro Costa")
    ticket2 = sistema.criar_ticket(
        titulo="Implementar autenticação de dois fatores",
        descricao="Adicionar suporte a 2FA na plataforma",
        prioridade=PrioridadeEnum.MEDIA.name,
        categoria="Feature",
        atribuido_a="João Silva"
    )
    sistema.definir_usuario("Admin")
    ticket3 = sistema.criar_ticket(
        titulo="Backup do servidor caiu",
        descricao="Sistema de backup automático parou de funcionar",
        prioridade=PrioridadeEnum.CRITICA.name,
        categoria="Infraestrutura",
        atribuido_a="Carlos Lima"
    )
    print("\n📝 Realizando operações nos tickets...\n")
    sistema.definir_usuario("Maria Santos")
    sistema.atualizar_status(ticket1.id, StatusEnum.EM_ANDAMENTO.value)
    sistema.adicionar_comentario(ticket1.id, "Iniciando investigação do problema")
    sistema.definir_usuario("João Silva")
    sistema.atualizar_status(ticket2.id, StatusEnum.EM_ANDAMENTO.value)
    sistema.definir_usuario("Carlos Lima")
    sistema.atualizar_status(ticket3.id, StatusEnum.EM_ANDAMENTO.value)
    sistema.adicionar_comentario(ticket3.id, "Iniciando reparo urgente")
    sistema.atualizar_status(ticket3.id, StatusEnum.RESOLVIDO.value)
    print("\n\n" + sistema.visualizar_ticket(ticket1.id))
    print("\n" + sistema.gerar_relatorio_completo())
    print("\n✓ Demonstração concluída!")
    print("Para acessar a interface gráfica, reinicie a aplicação!\n")


def launch_public_submit(theme_name="claro"):
    """Abre uma janela pública para abrir um chamado (sem controles administrativos).

    Usa o design system do TicketFlow e importa tkinter de forma preguiçosa.
    """
    import tkinter as tk
    from tkinter import ttk, messagebox

    sistema = SistemaTickets()
    root = tk.Tk()
    root.title("Abrir Chamado — TicketFlow")
    root.geometry("520x560")
    p = aplicar_tema(root, theme_name)

    header = ttk.Frame(root, style="Header.TFrame", padding=(SP["lg"], SP["md"]))
    header.pack(fill="x")
    ttk.Label(header, text="🎫 Abrir novo chamado", style="Title.TLabel").pack(side="left")

    frm = ttk.Frame(root, style="Card.TFrame", padding=SP["lg"])
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text="Seu nome (opcional)", style="Muted.TLabel").pack(anchor="w")
    nome_entry = ttk.Entry(frm)
    nome_entry.pack(fill="x", pady=(SP["xs"], SP["sm"]))

    ttk.Label(frm, text="Título *", style="Muted.TLabel").pack(anchor="w")
    titulo_entry = ttk.Entry(frm)
    titulo_entry.pack(fill="x", pady=(SP["xs"], SP["sm"]))

    ttk.Label(frm, text="Descrição *", style="Muted.TLabel").pack(anchor="w")
    desc_text = tk.Text(frm, height=7, wrap="word", relief="flat", bg=p["surface_alt"],
                        fg=p["text"], insertbackground=p["text"], padx=SP["sm"], pady=SP["sm"])
    desc_text.pack(fill="both", expand=True, pady=(SP["xs"], SP["sm"]))

    ttk.Label(frm, text="Prioridade", style="Muted.TLabel").pack(anchor="w")
    prio_var = tk.StringVar(value=PrioridadeEnum.MEDIA.name)
    ttk.Combobox(frm, textvariable=prio_var, values=[x.name for x in PrioridadeEnum],
                 state="readonly").pack(fill="x", pady=(SP["xs"], SP["sm"]))

    ttk.Label(frm, text="Categoria (opcional)", style="Muted.TLabel").pack(anchor="w")
    cat_entry = ttk.Entry(frm)
    cat_entry.pack(fill="x", pady=(SP["xs"], SP["md"]))

    def enviar():
        titulo = titulo_entry.get().strip()
        descricao = desc_text.get("1.0", "end").strip()
        if not titulo or not descricao:
            messagebox.showerror("Erro", "Título e descrição são obrigatórios.", parent=root)
            return
        nome = nome_entry.get().strip() or None
        if nome:
            sistema.definir_usuario(nome)
        sistema.criar_ticket(titulo=titulo, descricao=descricao, prioridade=prio_var.get(),
                             categoria=cat_entry.get().strip() or None)
        messagebox.showinfo("Sucesso", "Chamado enviado com sucesso. Obrigado!", parent=root)
        root.destroy()

    ttk.Button(frm, text="Enviar chamado", style="Success.TButton", command=enviar).pack(fill="x")
    root.mainloop()


def launch_admin_view():
    """Atalho para abrir a interface administrativa completa (mesma InterfaceGUI)."""
    app = InterfaceGUI()
    app.run()


def menu_principal():
    """Menu principal com opções para usuário"""
    print("\n╔════════════════════════════════════════════════════════════════╗")
    print("║                    TICKETFLOW - MENU PRINCIPAL                 ║")
    print("╚════════════════════════════════════════════════════════════════╝\n")
    print("Bem-vindo ao TicketFlow - Sistema de Gerenciamento de Chamados!\n")
    print("1. 🎫 Abrir Interface Gráfica (RECOMENDADO)")
    print("2. 💻 Usar Interface de Linha de Comando (CLI)")
    print("3. 📋 Executar Demonstração")
    print("4. ❌ Sair\n")
    
    while True:
        try:
            opcao = input("Escolha uma opção (1-4): ").strip()
            if opcao == "1":
                print("\n🚀 Iniciando interface gráfica...\n")
                app = InterfaceGUI()
                app.run()
                break
            elif opcao == "2":
                print("\n💻 Iniciando interface CLI...\n")
                interface_cli = InterfaceCLI()
                interface_cli.executar()
                break
            elif opcao == "3":
                executar_demo()
                break
            elif opcao == "4":
                print("\n👋 Até logo!")
                sys.exit(0)
            else:
                print("❌ Opção inválida! Tente novamente.")
        except KeyboardInterrupt:
            print("\n\n👋 Aplicação encerrada pelo usuário.")
            sys.exit(0)
        except Exception as e:
            print(f"❌ Erro: {str(e)}")

if __name__ == "__main__":
    try:
        if len(sys.argv) > 1 and sys.argv[1] == "--demo":
            executar_demo()
        elif len(sys.argv) > 1 and sys.argv[1] == "--cli":
            interface_cli = InterfaceCLI()
            interface_cli.executar()
        else:
            menu_principal()
    except Exception as e:
        print(f"\n❌ Erro fatal: {str(e)}")
        sys.exit(1)
    
