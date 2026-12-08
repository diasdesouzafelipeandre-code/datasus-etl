# Fontes e licenças

Este documento registra de onde vêm os dados e o software do projeto, o que as fontes dizem sobre uso e redistribuição, e as regras que o projeto adota. Não é aconselhamento jurídico.

Última revisão: 08/12/2026.

## Fonte dos dados

| Item | Detalhe |
| --- | --- |
| Base | SINAN, notificações de dengue (microdados anonimizados) |
| Responsável | Ministério da Saúde, Secretaria de Vigilância em Saúde e Ambiente (SVSA), que gerencia o SINAN |
| Período carregado | Arquivos anuais de 2019 a 2024. As datas de notificação vão de dez/2018 a abr/2025. |
| Volume | 12.678.118 notificações no banco, na execução registrada no notebook |
| Dicionário | [SINAN Dengue/Chikungunya](https://portalsinan.saude.gov.br/images/documentos/Agravos/Dengue/DIC_DADOS_ONLINE.pdf); ver [dicionario_de_dados.md](dicionario_de_dados.md) |

### Como os dados foram obtidos

Os arquivos são baixados com o [PySUS](https://github.com/AlertaDengue/PySUS) por `src/extract/dengue_collector.py`. O PySUS lê de mais de uma origem (FTP do DATASUS, espelho em S3, OpenDataSUS e dados.gov.br). Para reproduzir o resultado, preencha:

- Versão do PySUS: `____` (a mesma de `requirements.txt`)
- Origem dos arquivos:
  - [ ] espelho S3 (padrão do PySUS)
  - [ ] FTP do DATASUS (`source="origin"`)
  - [ ] OpenDataSUS
- Data da coleta: `__/__/____`

Onde obter os dados diretamente:

- [Transferência de arquivos do DATASUS](https://datasus.saude.gov.br/transferencia-de-arquivos/): Fonte "SINAN", Modalidade "DADOS", UF "BR", agravo e ano. Os dicionários ficam na modalidade "documentação".
- [Microdados de agravos de notificação (gov.br)](https://www.gov.br/saude/pt-br/acesso-a-informacao/sic/dados-em-transparencia-ativa/svsa/agravos-de-notificacoes).

## O que as fontes dizem sobre uso

Verificado em dezembro de 2026 nas páginas oficiais:

- As páginas do Ministério da Saúde sobre agravos de notificação e arboviroses dizem que os dados são "disponibilizados de forma aberta e anonimizados", e que o menor nível de desagregação é o município. Não descrevem o método de anonimização.
- Essas páginas **não trazem** termos de uso específicos para os microdados, obrigação de citar a fonte, restrições de redistribuição nem uma licença específica.
- O rodapé do site declara o conteúdo sob [Creative Commons Atribuição-SemDerivações 3.0](https://creativecommons.org/licenses/by-nd/3.0/deed.pt_BR) (CC BY-ND 3.0). As páginas não dizem que essa licença cobre os microdados baixados pelo DATASUS.
- O [Plano de Dados Abertos do Ministério da Saúde 2024–2026](https://www.gov.br/saude/pt-br/acesso-a-informacao/dados-abertos/pda/plano-de-dados-abertos-ms-2024-2026.pdf/@@download/file) prevê que as licenças sejam definidas e explicitadas no portal de dados abertos, mantendo a licença e a citação da fonte, com base na política de dados abertos federal (Decreto nº 8.777/2016; o plano grafa o ano como 2006, provável erro de digitação). O plano não define uma licença padrão para os dados.

**A confirmar:** a licença declarada na página do conjunto "Arboviroses – Dengue" do [Portal de Dados Abertos do SUS](https://dadosabertos.saude.gov.br/). Não foi possível abrir essa página ao escrever este documento. Abra o conjunto, copie o campo de licença e registre aqui:

- Licença declarada: `____`
- Data da consulta: `__/__/____`

## Regras adotadas pelo projeto

Estas são decisões do projeto, tomadas porque a fonte não define termos de redistribuição e porque os registros, mesmo anonimizados, combinam município, datas e idade:

1. Não publicar os CSVs, o banco `dengue.db` nem amostras com registros individuais.
2. Publicar apenas código, documentação e resultados agregados.
3. Citar a fonte no README, nos gráficos e em qualquer relatório derivado.
4. Não tentar reidentificar pessoas nem cruzar a base com outras para esse fim.
5. Em recortes finos (município, faixa etária e sexo), ocultar ou agrupar células com poucas ocorrências antes de divulgar.
6. Manter as saídas dos notebooks sem linhas individuais (`head()`, amostras).

## Como citar

> BRASIL. Ministério da Saúde. Secretaria de Vigilância em Saúde e Ambiente. *Sistema de Informação de Agravos de Notificação (SINAN): dengue*. Brasília, DF. Disponível em: https://datasus.saude.gov.br/transferencia-de-arquivos/. Acesso em: `__/__/____`.

Para o software de coleta: PySUS (AlertaDengue), https://github.com/AlertaDengue/PySUS.

## Limitações da fonte que afetam a reprodutibilidade

- Os arquivos do SINAN são atualizados; os mais recentes podem ser preliminares e mudar entre downloads. Por isso a data da coleta e a versão do PySUS são registradas acima.
- Uma notificação não é um caso confirmado: o conjunto inclui casos suspeitos e descartados (ver `classi_fin`).
- Anos recentes tendem a ter mais casos com evolução ainda em investigação.

## Licenças de software

| Pacote | Uso | Licença |
| --- | --- | --- |
| PySUS | Download dos dados | GPL-3.0 (conforme o repositório do projeto) |
| pandas | Transformação | BSD 3-Clause |
| SQLAlchemy | Modelo e carga | MIT |
| Pydantic | Validação | MIT |

Para pandas, SQLAlchemy e Pydantic, as licenças são as informadas nas páginas dos próprios pacotes; confira com `pip-licenses` antes de publicar, para cobrir também as demais dependências de `requirements.txt`.

O PySUS é instalado como dependência (listado em `requirements.txt`) e não faz parte do código deste repositório, que é licenciado sob MIT (ver abaixo). A GPL-3.0 impõe condições a quem distribui o PySUS ou um conjunto que o inclua, como uma imagem de contêiner ou um programa empacotado com ele: nesse caso, os termos da GPL-3.0 valem para o conjunto. Distribuir apenas este repositório não inclui código do PySUS. Há interpretações diferentes sobre se um programa que importa uma biblioteca GPL precisa ser, ele próprio, GPL; quem quiser eliminar a dúvida pode licenciar o código sob GPL-3.0. Se isso for relevante para um uso comercial ou uma distribuição empacotada, consulte um advogado.

## Licença deste repositório

O código e a documentação deste repositório são distribuídos sob a [Licença MIT](LICENSE), com copyright de 2026 de Felipe André Dias de Souza. A MIT exige manter o aviso de copyright e o texto da licença em cópias do software.

A licença MIT **não cobre**:

- **os dados**, que continuam sujeitos aos termos da fonte descritos acima (e às regras do projeto, que proíbem publicar CSVs e bancos);
- **o PySUS e as demais dependências**, que mantêm as próprias licenças.

## Histórico de verificação

| Item | Resultado | Data |
| --- | --- | --- |
| Dicionário oficial SINAN Dengue/Chikungunya | Códigos de `diabetes`, `hipertensa`, `hospitaliz`, `tpautocto`, `classi_fin`, `evolucao` e datas conferidos | 08/12/2026 |
| Páginas do Ministério da Saúde sobre microdados | Ausência de termos de uso e de licença específica dos microdados confirmada | 08/12/2026 |
| Plano de Dados Abertos 2024–2026 | Sem licença padrão para os dados | 08/12/2026 |
| Licença do PySUS | GPL-3.0 | 08/12/2026 |
| Arquivo `LICENSE` do projeto | Texto padrão da licença MIT, copyright 2026 | 08/12/2026 |
| Página do conjunto no OpenDataSUS | Não consultada (acesso falhou) | pendente |
| Dicionário de notificação individual | Não reconferido; campos de identificação seguem a definição habitual | pendente |