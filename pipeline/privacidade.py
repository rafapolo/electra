"""Regra de privacidade do SIGA, compartilhada pelo pipeline e pelos testes: o nome do dono só sai
quando é pessoa jurídica (ou usina acima de 100 kW). A lista é de marcas no nome, em maiúsculas."""
PJ = ("LTDA", "S.A", "S/A", " SA ", "EIRELI", " ME ", "COOPERATIVA", "CONDOMINIO", "CONDOMÍNIO", "ASSOCIA", "COMPANHIA",
      "CIA", "EMPRESA", "PREFEITURA", "MUNICIP", "ESTADO", "UNIVERSIDADE", "INSTITUTO", "FUNDA", "MITRA", "IGREJA",
      "SERVICO", "SERVIÇO", "CONSORCIO", "CONSÓRCIO", "ENERGIA", "AGRO", "INDUSTRIA", "INDÚSTRIA", "COMERCIO", "COMÉRCIO",
      "HOSPITAL", "CLUBE", "COLEGIO", "COLÉGIO", "ESCOLA", "BANCO", "HOLDING", "PARTICIPA", "GERACAO", "GERAÇÃO", "USINA")


def empresa(nome):
    return any(m in f" {(nome or '').upper()} " for m in PJ)
