"""
=====================================================================
CONFIGURAÇÕES CENTRAIS DO SISTEMA DE PROVISIONAMENTO
=====================================================================
Altere as variáveis abaixo para ajustar o comportamento do sistema
sem necessidade de modificar o código-fonte das demais camadas.
"""

import os

# ------------------------------------------------------------------
# ENDPOINT DA API SOAP
# Altere para apontar para outro servidor de provisionamento
# ------------------------------------------------------------------
SOAP_API_URL = "http://10.51.34.61:7575/ctbc"

# Tempo máximo de espera por resposta da API (segundos)
SOAP_TIMEOUT = 30

# Cabeçalho SOAPAction (ajustar conforme o WSDL do serviço)
SOAP_ACTION = ""

# ------------------------------------------------------------------
# DIRETÓRIO DOS TEMPLATES XML
# Os arquivos .xml usados como corpo das requisições SOAP ficam aqui.
# Para trocar o payload, edite o arquivo correspondente no diretório
# sem mexer no código Python.
# ------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XML_TEMPLATE_DIR = os.path.join(BASE_DIR, "xml_templates")

# ------------------------------------------------------------------
# CONFIGURAÇÃO DE CAMPOS OBRIGATÓRIOS – CELULAR / LISTAGEM
#
# Valores aceitos:
#   "both"       → Telefone E IMSI são obrigatórios
#   "phone_only" → Apenas o telefone é obrigatório
#   "imsi_only"  → Apenas o IMSI é obrigatório
#
# Altere esta variável para ajustar a validação do formulário.
# ------------------------------------------------------------------
CELULAR_LISTAGEM_REQUIRED_FIELDS = "both"

# ------------------------------------------------------------------
# CONFIGURAÇÃO DA APLICAÇÃO FLASK
# ------------------------------------------------------------------
SECRET_KEY = "provisioning-secret-key-change-in-production"
DEBUG = True
