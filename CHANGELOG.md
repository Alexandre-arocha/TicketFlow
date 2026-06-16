# 📜 Changelog - TicketFlow

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

---

## [2.1] - 2026-06-16

### 🎨 Design System e Modernização da Interface

#### ✨ Adicionado
- **Design System próprio** em `main.py`:
  - Tokens de cor (`THEMES`), tipografia (`FONTS`) e espaçamento (`SP`)
  - Temas **claro** e **escuro** com paleta completa
  - Tons semânticos por status (`STATUS_TONE`) e prioridade (`PRIORIDADE_TONE`)
  - Função `aplicar_tema(root, nome)` que configura os estilos `ttk`
- **Interface gráfica modernizada** (migrada de tkinter cru para `ttk`):
  - Barra de estatísticas (total, abertos, em andamento, críticos)
  - Lista em tabela (`Treeview`) com linhas coloridas por prioridade
  - Filtros por status/prioridade e busca em tempo real
  - Painel de detalhes com comentários e histórico
  - **Alternância de tema claro/escuro** com um clique
  - Diálogos de status/prioridade com seleção (combobox) em vez de texto livre
- Janelas pública (`abrir_chamado`) e de cadastro (`create_account`) também
  passaram a usar o design system.
- Novos testes de lógica: comentários, relatório, autenticação e design system.

#### 🔧 Corrigido / Melhorado
- **Núcleo desacoplado da GUI**: o tkinter agora é importado de forma
  preguiçosa. Modelos, persistência, lógica e CLI funcionam em ambientes sem
  tkinter ou sem display (antes, qualquer `import main` falhava sem tkinter).
- **Testes rodam headless**: o teste de tkinter é pulado quando a biblioteca
  não está disponível, em vez de quebrar toda a suíte.
- **README atualizado** para refletir os arquivos reais do projeto e documentar
  o design system (versões anteriores referenciavam arquivos inexistentes).

---

## [2.0] - 2025-12-24

### 🎉 NOVO - Interface Gráfica Completa

#### ✨ Adicionado
- **Interface Gráfica (GUI)** com tkinter
  - Layout moderno com 2 painéis principais
  - Painel esquerdo com filtros e lista de tickets
  - Painel direito com detalhes do ticket
  - Sistema de temas personalizáveis

- **7 Temas Inclusos**
  - THEME_DEFAULT (Moderno)
  - THEME_DARK (Escuro)
  - THEME_LIGHT (Claro)
  - THEME_CORPORATE (Corporativo)
  - THEME_MINIMAL (Minimalista)
  - THEME_NEON (Neon/Gamer)
  - THEME_SOLARIZED (Para Desenvolvedores)

- **Funcionalidades da Interface**
  - 🔍 Pesquisa em tempo real
  - 🎯 Filtros por status e prioridade
  - 👁️ Duplo clique para visualizar
  - 📋 Relatórios completos
  - 💬 Gerenciamento de comentários
  - ⭐ Alteração de prioridade
  - 🎯 Mudança de status
  - ✏️ Atribuição de tickets
  - 🗑️ Deleção de tickets
  - 📱 Design responsivo

- **Menu Principal Aprimorado**
  - Opção 1: Interface Gráfica (padrão)
  - Opção 2: Interface CLI
  - Opção 3: Demonstração
  - Opção 4: Sair

- **Inicializadores Rápidos**
  - `run_gui.py` - Abrir diretamente a GUI
  - `run_cli.py` - Abrir diretamente a CLI

- **Sistema de Configuração**
  - `config.py` com temas e configurações
  - Suporte para múltiplos temas
  - Personalizações de tamanho de janela
  - Configurações de comportamento

- **Documentação Abrangente**
  - `GUIA_USUARIO.md` - Guia completo de uso
  - `DOCUMENTACAO.md` - Documentação técnica
  - `CHANGELOG.md` - Este arquivo
  - README.md atualizado

- **Testes Automatizados**
  - `test_functionality.py` com 5 testes
  - Validação de importações
  - Testes de criação de tickets
  - Verificação de tkinter
  - Testes de persistência
  - Testes de operações de status

#### 🎨 Melhorias de Interface
- Emojis para melhor visualização
- Cores temáticas consistent
- Botões com hover effects
- Layouts responsivos
- Tipografia melhorada

#### 📊 Melhorias de Funcionalidade
- Ordenação automática por prioridade
- Filtros combinados em tempo real
- Visualização de status com emojis
- Confirmação de ações críticas

#### 🔧 Refatoração Técnica
- Reorganização do main.py com menu
- Melhor separação de responsabilidades
- Código mais limpo e documentado

#### 📝 Documentação
- Guia completo do usuário
- Documentação técnica detalhada
- Exemplos de uso
- Troubleshooting

### 🐛 Corrigido
- Melhor tratamento de erros na GUI
- Validação de entrada aprimorada
- Sincronização de dados

### ⚠️ Quebra de Compatibilidade
- main.py agora exibe menu interativo (antes ia direto para CLI)
- Para CLI direto: `python run_cli.py` ou `python main.py --cli`
- Para GUI direto: `python run_gui.py`

---

## [1.0] - Versão Anterior

### ✨ Features Originais
- ✅ Gerenciamento completo de tickets
- ✅ Interface CLI funcional
- ✅ Persistência em JSON
- ✅ Sistema de prioridades
- ✅ Sistema de status
- ✅ Comentários e histórico
- ✅ Relatórios
- ✅ Filtros básicos

---

## 📈 Estatísticas v2.0

| Métrica | Valor |
|---------|-------|
| Novas Linhas de Código | ~800 |
| Arquivos Novos | 7 |
| Temas Adicionados | 7 |
| Documentação (páginas) | 3 |
| Testes Inclusos | 5 |
| Emojis Adicionados | 40+ |

---

## 🎯 Próximas Versões (Roadmap)

### v2.1
- [ ] Modo Dark por padrão
- [ ] Atalhos de teclado
- [ ] Exportação para CSV/Excel
- [ ] Backup automático aprimorado

### v2.5
- [ ] Autenticação de usuários
- [ ] Banco de dados (SQLite)
- [ ] Permissões por usuário
- [ ] Notificações em tempo real

### v3.0
- [ ] API REST
- [ ] Aplicação Mobile
- [ ] Suporte a PostgreSQL
- [ ] Dashboard com gráficos
- [ ] Sistema de plugins

---

## 🙏 Contribuições

Se encontrou um bug ou tem sugestões, não hesite em reportar!

---

## 📄 Licença

Código licenciado sob MIT License. Ver [LICENSE](LICENSE) para detalhes.

---

**Status**: ✅ Produção  
**Data**: 24 de Dezembro de 2025  
**Versão Atual**: 2.0

