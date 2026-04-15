"""
=====================================================================
CAMADA DE INTEGRAÇÃO SOAP
=====================================================================
Responsável por:
  1. Carregar o template XML do diretório xml_templates/
  2. Substituir os placeholders pelos valores do formulário
  3. Enviar a requisição HTTP para a API SOAP
  4. Tratar erros de comunicação e retornar resultado padronizado

Para trocar o payload SOAP:
  - Edite o arquivo correspondente em xml_templates/
  - Não é necessário alterar este módulo

Para adicionar novos serviços SOAP:
  - Crie um novo template XML em xml_templates/
  - Chame send_soap_request() com o nome do template e os valores
"""

import os
import requests
from config.settings import SOAP_API_URL, SOAP_TIMEOUT, SOAP_ACTION, XML_TEMPLATE_DIR


def load_xml_template(template_filename: str) -> str:
    """
    Carrega o conteúdo de um arquivo XML do diretório de templates.

    Args:
        template_filename: Nome do arquivo XML (ex.: 'celular_listagem.xml')

    Returns:
        String com o conteúdo do arquivo XML.

    Raises:
        FileNotFoundError: Se o arquivo não existir no diretório configurado.
    """
    template_path = os.path.join(XML_TEMPLATE_DIR, template_filename)
    if not os.path.exists(template_path):
        raise FileNotFoundError(
            f"Template XML não encontrado: {template_path}\n"
            f"Verifique o diretório configurado em config/settings.py → XML_TEMPLATE_DIR"
        )
    with open(template_path, "r", encoding="utf-8") as f:
        return f.read()


def build_soap_envelope(template_filename: str, replacements: dict) -> str:
    """
    Monta o envelope SOAP substituindo os placeholders pelo valores reais.

    Args:
        template_filename: Nome do template XML a carregar.
        replacements: Dicionário {placeholder: valor} para substituição.
                      Exemplo: {"VALOR_DO_TELEFONE": "11999999999",
                                "VALOR_DO_IMSI": "724310000000001"}

    Returns:
        String com o XML pronto para envio.
    """
    xml_content = load_xml_template(template_filename)
    for placeholder, value in replacements.items():
        xml_content = xml_content.replace(placeholder, value)
    return xml_content


def send_soap_request(template_filename: str, replacements: dict) -> dict:
    """
    Executa o fluxo completo: monta o envelope, envia e retorna resultado.

    Args:
        template_filename: Nome do template XML em xml_templates/.
        replacements: Valores a substituir no template.

    Returns:
        Dicionário com:
          - success (bool): True se a chamada foi bem-sucedida.
          - data (str): Corpo da resposta XML quando success=True.
          - error (str): Mensagem de erro quando success=False.
          - xml_sent (str): XML enviado (útil para debug).
    """
    # Monta o envelope SOAP com os valores do formulário
    try:
        xml_envelope = build_soap_envelope(template_filename, replacements)
    except FileNotFoundError as e:
        return {"success": False, "error": str(e), "xml_sent": None}

    headers = {
        "Content-Type": "text/xml; charset=utf-8",
        "SOAPAction": SOAP_ACTION,
    }

    try:
        response = requests.post(
            SOAP_API_URL,
            data=xml_envelope.encode("utf-8"),
            headers=headers,
            timeout=SOAP_TIMEOUT,
        )
        response.raise_for_status()
        return {
            "success": True,
            "data": response.text,
            "xml_sent": xml_envelope,
            "status_code": response.status_code,
        }

    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": (
                f"Timeout: A requisição excedeu {SOAP_TIMEOUT}s sem resposta. "
                "Verifique a disponibilidade do serviço."
            ),
            "xml_sent": xml_envelope,
        }

    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error": (
                f"Erro de conexão: Não foi possível conectar ao servidor {SOAP_API_URL}. "
                "Verifique a rede e o endereço da API."
            ),
            "xml_sent": xml_envelope,
        }

    except requests.exceptions.HTTPError as exc:
        return {
            "success": False,
            "error": f"Erro HTTP {exc.response.status_code}: {exc.response.text[:500]}",
            "xml_sent": xml_envelope,
        }

    except Exception as exc:  # pylint: disable=broad-except
        return {
            "success": False,
            "error": f"Erro inesperado: {str(exc)}",
            "xml_sent": xml_envelope,
        }
