#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
🧪 Teste de Funcionalidade do TicketFlow

Os testes de núcleo (modelos, persistência, lógica, autenticação e design
system) rodam sem depender de tkinter ou de um display gráfico. O teste de
tkinter é opcional: se a biblioteca não estiver instalada, ele é PULADO em vez
de falhar a suíte.
"""

import sys
import os

# Marcador para testes pulados (dependências opcionais ausentes).
SKIP = "skip"


def test_imports():
    """Importa os símbolos públicos a partir de main.py (sem exigir tkinter)."""
    print("\n" + "=" * 60)
    print("🧪 TESTE 1: Importar Módulos")
    print("=" * 60)
    try:
        from main import (
            Ticket, PrioridadeEnum, StatusEnum, GerenciadorDados,
            SistemaTickets, UserManager, InterfaceCLI, InterfaceGUI,
            THEMES, aplicar_tema,
        )
        print("✅ Importado de main.py (núcleo desacoplado da GUI)")
        return True
    except Exception as e:
        print(f"❌ Erro ao importar: {e}")
        return False


def test_ticket_creation():
    """Cria tickets e confere a listagem."""
    print("\n" + "=" * 60)
    print("🧪 TESTE 2: Criar Tickets")
    print("=" * 60)
    test_file = "test_tickets.json"
    try:
        from main import SistemaTickets, PrioridadeEnum
        sistema = SistemaTickets(test_file)
        sistema.definir_usuario("Teste User")
        ticket = sistema.criar_ticket(
            titulo="Ticket de Teste", descricao="Descrição de teste",
            prioridade=PrioridadeEnum.MEDIA.name, categoria="Teste",
        )
        print(f"✅ Ticket criado: {ticket.id}")
        print(f"✅ Total de tickets: {len(sistema.listar_tickets())}")
        return True
    except Exception as e:
        print(f"❌ Erro ao criar ticket: {e}")
        return False
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_tkinter():
    """Verifica tkinter (opcional). Pula o teste quando ausente."""
    print("\n" + "=" * 60)
    print("🧪 TESTE 3: Verificar Tkinter (opcional)")
    print("=" * 60)
    try:
        import tkinter
        print(f"✅ tkinter disponível — versão Tk {tkinter.TkVersion}")
        return True
    except ImportError:
        print("⏭️  tkinter não instalado — teste pulado (a GUI exige tkinter).")
        return SKIP


def test_json_persistence():
    """Salva e recarrega um ticket de uma nova instância."""
    print("\n" + "=" * 60)
    print("🧪 TESTE 4: Persistência JSON")
    print("=" * 60)
    test_file = "test_persistence.json"
    try:
        from main import SistemaTickets, PrioridadeEnum
        s1 = SistemaTickets(test_file)
        s1.definir_usuario("User 1")
        ticket_id = s1.criar_ticket(
            titulo="Teste Persistência", descricao="Teste",
            prioridade=PrioridadeEnum.ALTA.name,
        ).id
        print(f"✅ Ticket salvo: {ticket_id}")
        loaded = SistemaTickets(test_file).gerenciador.obter_ticket(ticket_id)
        if loaded and loaded.titulo == "Teste Persistência":
            print("✅ Dados recuperados corretamente")
            return True
        raise Exception("Dados não foram recuperados")
    except Exception as e:
        print(f"❌ Erro de persistência: {e}")
        return False
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_status_operations():
    """Percorre todos os status e confere o registro de histórico."""
    print("\n" + "=" * 60)
    print("🧪 TESTE 5: Operações de Status e Histórico")
    print("=" * 60)
    test_file = "test_status.json"
    try:
        from main import SistemaTickets, StatusEnum, PrioridadeEnum
        sistema = SistemaTickets(test_file)
        sistema.definir_usuario("Test User")
        ticket = sistema.criar_ticket(
            titulo="Teste Status", descricao="Teste",
            prioridade=PrioridadeEnum.MEDIA.name,
        )
        for status in StatusEnum:
            sistema.atualizar_status(ticket.id, status.value)
        atual = sistema.gerenciador.obter_ticket(ticket.id)
        assert atual.status == StatusEnum.REABERTO.value
        assert len(atual.historico) >= len(list(StatusEnum))
        print(f"✅ Histórico registrado com {len(atual.historico)} entradas")
        return True
    except Exception as e:
        print(f"❌ Erro ao testar status: {e}")
        return False
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_comments_and_report():
    """Adiciona comentário e valida o relatório agregado."""
    print("\n" + "=" * 60)
    print("🧪 TESTE 6: Comentários e Relatório")
    print("=" * 60)
    test_file = "test_report.json"
    try:
        from main import SistemaTickets, PrioridadeEnum
        sistema = SistemaTickets(test_file)
        sistema.definir_usuario("Repórter")
        ticket = sistema.criar_ticket("Bug", "desc", PrioridadeEnum.CRITICA.name)
        sistema.adicionar_comentario(ticket.id, "Primeiro comentário")
        recarregado = sistema.gerenciador.obter_ticket(ticket.id)
        assert len(recarregado.comentarios) == 1
        stats = sistema.obter_estatisticas()
        assert stats["total_tickets"] == 1
        assert stats["tickets_criticos"] == 1
        print(f"✅ Comentário salvo e relatório agregado: {stats['total_tickets']} ticket(s)")
        return True
    except Exception as e:
        print(f"❌ Erro em comentários/relatório: {e}")
        return False
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_user_manager():
    """Cria usuário e valida autenticação (sucesso e falha)."""
    print("\n" + "=" * 60)
    print("🧪 TESTE 7: Autenticação de Usuários")
    print("=" * 60)
    test_file = "test_users.json"
    try:
        from main import UserManager
        um = UserManager(test_file)
        assert um.create_user("joao", "senha123")
        assert not um.create_user("joao", "outra")  # duplicado
        assert um.authenticate("joao", "senha123") is not None
        assert um.authenticate("joao", "errada") is None
        assert um.authenticate("admin", "adim") is not None  # admin padrão
        print("✅ Criação e autenticação de usuários funcionando")
        return True
    except Exception as e:
        print(f"❌ Erro no UserManager: {e}")
        return False
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_design_system():
    """Valida tokens e temas do design system (sem renderizar)."""
    print("\n" + "=" * 60)
    print("🧪 TESTE 8: Design System (tokens e temas)")
    print("=" * 60)
    try:
        from main import THEMES, FONTS, SP, STATUS_TONE, PRIORIDADE_TONE
        assert {"claro", "escuro"} <= set(THEMES)
        chaves = {"bg", "surface", "text", "primary", "success", "warning", "danger"}
        for nome, tema in THEMES.items():
            assert chaves <= set(tema), f"tema {nome} sem tokens obrigatórios"
        assert {"h1", "body", "stat"} <= set(FONTS)
        assert set(STATUS_TONE) and set(PRIORIDADE_TONE)
        print(f"✅ {len(THEMES)} temas com tokens completos")
        return True
    except Exception as e:
        print(f"❌ Erro no design system: {e}")
        return False


def main():
    print("\n" + "=" * 60)
    print("🎫 TICKETFLOW - TESTE DE FUNCIONALIDADE")
    print("=" * 60)

    results = [
        ("Importar Módulos", test_imports()),
        ("Criar Tickets", test_ticket_creation()),
        ("Tkinter (opcional)", test_tkinter()),
        ("Persistência JSON", test_json_persistence()),
        ("Operações de Status", test_status_operations()),
        ("Comentários e Relatório", test_comments_and_report()),
        ("Autenticação de Usuários", test_user_manager()),
        ("Design System", test_design_system()),
    ]

    print("\n" + "=" * 60)
    print("📊 RESUMO DOS TESTES")
    print("=" * 60)

    passed = sum(1 for _, r in results if r is True)
    skipped = sum(1 for _, r in results if r == SKIP)
    failed = sum(1 for _, r in results if r is False)

    for name, r in results:
        label = "✅ PASSOU" if r is True else ("⏭️  PULADO" if r == SKIP else "❌ FALHOU")
        print(f"{name:30} {label}")

    print("-" * 60)
    print(f"Total: {passed} passou, {skipped} pulado, {failed} falhou")

    if failed == 0:
        print("\n🎉 NENHUMA FALHA! TicketFlow está pronto para uso.\n")
        return 0
    print(f"\n⚠️  {failed} teste(s) falharam. Revise os erros acima.\n")
    return 1


if __name__ == "__main__":
    sys.exit(main())
