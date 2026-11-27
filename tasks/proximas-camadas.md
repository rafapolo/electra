# Próximas camadas do Electra

Aberto em 2026-11-27, ao fechar a v1 (`done/plataforma-v1.md`, onde estão as contagens e a
cobertura medidas). Aqui só o que ficou de fora do mapa. A coleta de dados novos (BDGD,
pacotes do CKAN da ANEEL, CCEE) está em `etl-datasets.md`; isto é o que se faz com o que já
está no lake ou vai chegar por lá.

## Distribuição (o terço do plano que não entrou na v1)

- [ ] **DEC/FEC por conjunto** (15.050 conjuntos, 2000–2026, `br_aneel_dadosabertos.indicadores_continuidade`):
  depende dos polígonos `CONJ` da BDGD (`etl-datasets.md`). Ler a gotcha
  `dec_fec_mensal_e_ponderado` antes: o anual é a soma de 12 meses ponderada por `NumCon`.
- [ ] **Tarifas** das 116 distribuidoras (`tarifas_homologadas`; gotcha
  `tarifas_duas_bases_e_duas_unidades`): pede a área de concessão; sem ela, município →
  distribuidora dominante pela GD (`SigAgente`).
- [ ] **Luz para Todos** (3,88 mi domicílios, 5.438 municípios, 2004–2026): já casa por
  `id_municipio`; camada de município como a GD.
- [ ] **Consumo por município** (hoje só UF no MME): SAMP da ANEEL por distribuidora (ver `etl-datasets.md`).

## Rede e usinas

- [ ] Transformadores (1.834, 471 GVA) e controle reativo (1.521) só aparecem somados na ficha
  da subestação: decidir se viram camada.
- [ ] Subestações ONS × EPE (`subestacoes_existente`) por nome + distância; a v1 usa só o ONS.
- [ ] Parques eólicos (`eol_poligonos_parque`) e os 16.993 aerogeradores no zoom alto.
- [ ] Os 7 CEG do ONS que não casam com o SIGA; 91 dos 531 com série horária não estão em operação no SIGA.
- [ ] Chave CEG com SIGEL e EPE (gotcha `ceg_chave_com_siga`).
- [ ] GD por CEP-5 (centroide do CNEFE, 95% casa) no zoom alto, nunca ponto por unidade consumidora.
- [ ] GD → subestação por `NomSubEstacao` (só 2.938 têm coordenada).
- [ ] Pedidos de acesso (gerador, distribuidor, consumidor) → subestação: medir casamento por nome.
- [ ] Interrupções de carga (8.389): achar a subestação no texto; senão por UF.
- [ ] Pontes com o rios-do-brasil: os 162 reservatórios do SIN e as barragens das UHE.
