from datetime import date, timedelta

from app.acessos import crud
from app.cadastros import crud as cadastros_crud, schemas as cadastros_schemas
from app.planos import crud as planos_crud, schemas as planos_schemas


def _criar_cadastro(db, *, ativo=False, data_validade=None):
    plano = planos_crud.criar_plano(
        db, planos_schemas.PlanoCreate(nome="Mensal", preco="99.90")
    )
    cadastro = cadastros_crud.criar_cadastro(
        db,
        cadastros_schemas.CadastroCreate(
            nome="Pessoa Teste", telefone="11999999999", plano_id=plano.id
        ),
        [],
    )
    cadastro.ativo = ativo
    cadastro.data_validade = data_validade
    db.commit()
    return cadastro


def test_validar_acesso_com_protocolo_inexistente_registra_negativa(db):
    resultado = crud.validar_acesso(db, " protocolo-inexistente ")

    assert resultado == (False, "Protocolo não encontrado", None)
    acessos = crud.listar_acessos(db)
    assert acessos[0].protocolo == "PROTOCOLO-INEXISTENTE"
    assert acessos[0].liberado is False


def test_validar_acesso_com_cadastro_ativo_e_vigente(db):
    cadastro = _criar_cadastro(
        db, ativo=True, data_validade=date.today() + timedelta(days=30)
    )

    resultado = crud.validar_acesso(db, cadastro.protocolo)

    assert resultado == (True, "Acesso liberado", "Pessoa Teste")


def test_listar_acessos_mais_recente_primeiro(db):
    crud.validar_acesso(db, "PROTOCOLO-1")
    crud.validar_acesso(db, "PROTOCOLO-2")

    acessos = crud.listar_acessos(db)

    assert [acesso.protocolo for acesso in acessos] == [
        "PROTOCOLO-2",
        "PROTOCOLO-1",
    ]
