"""
=====================================================================
SISTEMA DE PROVISIONAMENTO ONLINE – APLICAÇÃO PRINCIPAL
=====================================================================
Ponto de entrada da aplicação Flask.

Rotas disponíveis:
  /                           → Página inicial (boas-vindas)
  /celular                    → Menu de ações do módulo Celular
  /celular/listagem           → Formulário de consulta de linha celular
  /celular/listagem/consultar → Endpoint POST que executa a chamada SOAP
  /celular/ativacao           → Placeholder para futura ativação
  /celular/reset              → Placeholder para futuro reset
  /banda-larga                → Placeholder para módulo Banda Larga

Para adicionar novos módulos:
  1. Crie as rotas neste arquivo (ou em blueprints separados)
  2. Crie os templates HTML em templates/<modulo>/
  3. Crie o template XML em xml_templates/ (se necessário)
  4. Implemente a lógica SOAP em integrations/soap_client.py
"""

import re
from flask import Flask, render_template, request, redirect, url_for, jsonify

from config.settings import (
    SECRET_KEY,
    DEBUG,
    CELULAR_LISTAGEM_REQUIRED_FIELDS,
)
from integrations.soap_client import send_soap_request

# ------------------------------------------------------------------
# Inicialização da aplicação Flask
# ------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = SECRET_KEY


# ------------------------------------------------------------------
# UTILITÁRIOS
# ------------------------------------------------------------------

def sanitize_phone(phone: str) -> str:
    """Remove todos os caracteres não numéricos do telefone."""
    return re.sub(r"\D", "", phone)


def validate_listagem_form(phone: str, imsi: str) -> list[str]:
    """
    Valida os campos do formulário de Listagem conforme a parametrização
    definida em config/settings.py → CELULAR_LISTAGEM_REQUIRED_FIELDS.

    Valores aceitos para CELULAR_LISTAGEM_REQUIRED_FIELDS:
      "both"       → Telefone e IMSI obrigatórios
      "phone_only" → Apenas telefone obrigatório
      "imsi_only"  → Apenas IMSI obrigatório

    Returns:
        Lista de mensagens de erro (vazia quando o formulário é válido).
    """
    errors = []
    required = CELULAR_LISTAGEM_REQUIRED_FIELDS

    if required in ("both", "phone_only"):
        if not phone:
            errors.append("O campo Número de Telefone é obrigatório.")
        elif len(sanitize_phone(phone)) not in (10, 11):
            errors.append(
                "Telefone inválido. Informe DDD + número (10 ou 11 dígitos)."
            )

    if required in ("both", "imsi_only"):
        if not imsi:
            errors.append("O campo IMSI é obrigatório.")

    return errors


# ------------------------------------------------------------------
# ROTAS – PÁGINA INICIAL
# ------------------------------------------------------------------

@app.route("/")
def index():
    """Página inicial com mensagem de boas-vindas."""
    return render_template("index.html")


# ------------------------------------------------------------------
# ROTAS – MÓDULO CELULAR
# ------------------------------------------------------------------

@app.route("/celular")
def celular():
    """Página principal do módulo Celular com as ações disponíveis."""
    return render_template("celular/index.html")


@app.route("/celular/listagem", methods=["GET"])
def celular_listagem():
    """
    Exibe o formulário de consulta de linha celular.

    Os campos obrigatórios são controlados por:
      config/settings.py → CELULAR_LISTAGEM_REQUIRED_FIELDS
    """
    required = CELULAR_LISTAGEM_REQUIRED_FIELDS
    return render_template(
        "celular/listagem.html",
        required_fields=required,
    )


@app.route("/celular/listagem/consultar", methods=["POST"])
def celular_listagem_consultar():
    """
    Recebe o formulário, valida os dados e executa a chamada SOAP.

    O XML enviado é gerado a partir de:
      xml_templates/celular_listagem.xml
    Os valores VALOR_DO_TELEFONE e VALOR_DO_IMSI são substituídos
    dinamicamente pelos dados informados no formulário.
    """
    phone_raw = request.form.get("telefone", "").strip()
    imsi = request.form.get("imsi", "").strip()

    # Validação dos campos conforme parametrização
    errors = validate_listagem_form(phone_raw, imsi)
    if errors:
        return render_template(
            "celular/listagem.html",
            required_fields=CELULAR_LISTAGEM_REQUIRED_FIELDS,
            errors=errors,
            telefone=phone_raw,
            imsi=imsi,
        )

    # Telefone somente com dígitos para o envio SOAP
    phone_digits = sanitize_phone(phone_raw)

    # Substituição dinâmica dos placeholders no template XML
    replacements = {
        "VALOR_DO_TELEFONE": phone_digits,
        "VALOR_DO_IMSI": imsi,
    }

    # Envio da requisição SOAP
    result = send_soap_request("celular_listagem.xml", replacements)

    return render_template(
        "celular/listagem.html",
        required_fields=CELULAR_LISTAGEM_REQUIRED_FIELDS,
        result=result,
        telefone=phone_raw,
        imsi=imsi,
    )


@app.route("/celular/ativacao")
def celular_ativacao():
    """Placeholder para a funcionalidade de Ativação Celular (a implementar)."""
    return render_template("celular/ativacao.html")


@app.route("/celular/reset")
def celular_reset():
    """Placeholder para a funcionalidade de Reset Celular (a implementar)."""
    return render_template("celular/reset.html")


# ------------------------------------------------------------------
# ROTAS – MÓDULO BANDA LARGA
# ------------------------------------------------------------------

@app.route("/banda-larga")
def banda_larga():
    """
    Página principal do módulo Banda Larga.
    Preparada para receber futuras ações de provisionamento.
    """
    return render_template("banda_larga/index.html")


# ------------------------------------------------------------------
# PONTO DE ENTRADA
# ------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=DEBUG, host="0.0.0.0", port=5000)
