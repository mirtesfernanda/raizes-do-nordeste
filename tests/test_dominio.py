from datetime import date

import pytest

from raizes.domain.regras import ItemCardapio, ItemPedido, Pedido, RegraViolada, Status


def test_total_com_desconto():
    assert Pedido([ItemPedido(1, 2, 1200)], 400).total() == 2000


def test_item_junino_somente_na_epoca():
    item = ItemCardapio(mes_inicio=6, mes_fim=7)
    assert item.vendavel(True, date(2026, 6, 10))
    assert not item.vendavel(True, date(2026, 12, 10))


def test_cozinha_reduzida_nao_vende_item_completo():
    assert not ItemCardapio(requer_cozinha_completa=True).vendavel(False, date(2026, 6, 1))


@pytest.mark.parametrize("itens,desconto", [([], 0), ([ItemPedido(1, 1, 100)], 101)])
def test_pedido_invalido(itens, desconto):
    with pytest.raises(RegraViolada):
        Pedido(itens, desconto)


def test_nao_prepara_sem_pagamento():
    with pytest.raises(RegraViolada):
        Pedido([ItemPedido(1, 1, 100)]).mudar_status(Status.EM_PREPARO)
