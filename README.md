# 🎫 TicketFlow — Sistema de Gerenciamento de Chamados

**Versão 2.1** · Interface gráfica moderna (ttk) · Tema claro e escuro · CLI completa

Sistema para abrir e gerenciar chamados (tickets) com prioridade, status,
comentários e histórico completo. A interface gráfica usa um **design system**
próprio (tokens de cor, tipografia e espaçamento) com dois temas, e o núcleo
funciona de forma independente da GUI — inclusive em ambientes sem display.

---

## 🚀 Início rápido

```bash
# Menu principal (GUI, CLI ou demonstração)
python main.py

# Direto na interface de linha de comando
python main.py --cli

# Demonstração com dados de exemplo
python main.py --demo
```

> A interface gráfica exige **tkinter** (incluso na maioria das instalações do
> Python). Em Linux, instale com `sudo apt install python3-tk` se necessário.

### Pontos de entrada auxiliares

| Script | Para quê |
|--------|----------|
| `python admin_view.py` | Abre direto o painel administrativo (GUI). |
| `python admin_login.py` | Login de administrador via terminal e abre o painel. |
| `python abrir_chamado.py` | Janela pública para o usuário final abrir um chamado. |
| `python create_account.py` | Janela para criar uma nova conta de usuário. |

---

## 📦 Funcionalidades

### Gerenciamento de chamados
- Criar chamados com título, descrição, prioridade e categoria
- Atualizar status e prioridade
- Atribuir responsáveis
- Comentários com autor e data
- Histórico completo de todas as alterações
- Deleção com confirmação

### Estados e prioridades
| Status | | Prioridade | |
|--------|---|------------|---|
| 🔴 Aberto | 🟡 Em andamento | 🔥 Crítica | ⚠️ Alta |
| ⏸️ Pausado | ✅ Resolvido | 📌 Média | 💤 Baixa |
| ⬛ Fechado | 🔄 Reaberto | | |

### Interface gráfica (ttk)
- Barra de estatísticas (total, abertos, em andamento, críticos)
- Lista em tabela (`Treeview`) com linhas coloridas por prioridade
- Filtros por status, prioridade e busca em tempo real
- Painel de detalhes com comentários e histórico
- **Alternância de tema claro/escuro** com um clique

### CLI
Menu interativo completo no terminal para todas as operações, útil em
servidores e ambientes sem interface gráfica.

---

## 🎨 Design System

Os tokens de design ficam em `main.py` e são reutilizados por todas as janelas:

- **`THEMES`** — temas `"claro"` e `"escuro"`, cada um com paleta completa
  (`bg`, `surface`, `text`, `primary`, `success`, `warning`, `danger`, etc.).
- **`FONTS`** — escala tipográfica (`h1`, `h2`, `body`, `small`, `stat`, `mono`).
- **`SP`** — escala de espaçamento (múltiplos de 4px).
- **`STATUS_TONE` / `PRIORIDADE_TONE`** — mapeiam status e prioridade para uma
  cor semântica.
- **`aplicar_tema(root, nome)`** — configura os estilos `ttk` de um tema e
  devolve a paleta resolvida.

Para abrir a GUI já em um tema específico:

```python
from main import InterfaceGUI
InterfaceGUI(theme_name="escuro").run()
```

---

## 🗂️ Estrutura do projeto

```
TicketFlow/
├── main.py                 # Núcleo + design system + GUI + CLI (tudo consolidado)
├── admin_view.py           # Atalho: abre o painel administrativo (GUI)
├── admin_login.py          # Login de administrador (terminal) → painel
├── abrir_chamado.py        # Janela pública para abrir chamados
├── create_account.py       # Janela de criação de conta
├── test_functionality.py   # Testes (núcleo roda sem tkinter)
├── tickets.json            # Base de dados dos chamados (gerada/atualizada)
├── users.json              # Base de usuários (gerada em runtime)
├── README.md · CHANGELOG.md · LICENSE
```

`main.py` está organizado em seções: **Modelos** → **Persistência
(`GerenciadorDados`)** → **Lógica de negócio (`SistemaTickets`)** →
**Usuários (`UserManager`)** → **Design System** → **GUI (`InterfaceGUI`)** →
**CLI (`InterfaceCLI`)**.

---

## 👤 Usuários e autenticação

- Um administrador padrão é criado automaticamente: usuário **`admin`**,
  senha **`adim`**. Recomenda-se criar uma conta própria e trocar essa senha.
- As senhas são armazenadas como hash SHA‑256 em `users.json`.

---

## 🧪 Testes

```bash
python test_functionality.py
```

Os testes de núcleo (modelos, persistência, lógica, autenticação e design
system) **não dependem de tkinter**. O teste de tkinter é opcional: se a
biblioteca não estiver instalada, ele é **pulado** em vez de falhar a suíte.

---

## 🧱 Estrutura de um chamado (JSON)

```json
{
  "id": "ABC12345",
  "titulo": "Erro na tela de login",
  "descricao": "Usuários relatando erro ao fazer login",
  "prioridade": "ALTA",
  "status": "em_andamento",
  "criado_por": "João Silva",
  "atribuido_a": "Maria Santos",
  "categoria": "Bug",
  "criado_em": "2026-06-16T10:30:15",
  "atualizado_em": "2026-06-16T11:45:30",
  "comentarios": [],
  "historico": []
}
```

---

## 🎯 Roadmap

- [ ] Persistência em banco de dados (SQLite/PostgreSQL)
- [ ] API REST
- [ ] Exportação (CSV/PDF)
- [ ] Notificações
- [ ] Mais temas no design system

---

## 📜 Licença

Distribuído sob a licença **MIT**. Veja [LICENSE](LICENSE).
