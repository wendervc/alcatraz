/**
 * =====================================================================
 * SISTEMA DE PROVISIONAMENTO ONLINE – SCRIPTS GLOBAIS
 * =====================================================================
 * Funções utilitárias disponíveis em todas as páginas.
 * Carregado via base.html para garantir consistência de comportamento.
 */

"use strict";

/* ------------------------------------------------------------------
   MÁSCARA DE TELEFONE CELULAR – PADRÃO BRASIL
   Formata o input enquanto o usuário digita:
     10 dígitos → (11) 9999-9999   (fixo com DDD)
     11 dígitos → (11) 99999-9999  (celular com DDD)
   ------------------------------------------------------------------ */

/**
 * Aplica formatação de telefone celular brasileiro a um campo <input>.
 *
 * @param {HTMLInputElement} input - Elemento de input a ser formatado.
 */
function maskPhone(input) {
    // Remove tudo que não for dígito
    let digits = input.value.replace(/\D/g, "").slice(0, 11);

    let formatted = "";

    if (digits.length === 0) {
        formatted = "";
    } else if (digits.length <= 2) {
        // Apenas DDD
        formatted = `(${digits}`;
    } else if (digits.length <= 6) {
        // DDD + início do número
        formatted = `(${digits.slice(0, 2)}) ${digits.slice(2)}`;
    } else if (digits.length <= 10) {
        // Telefone fixo: (DDD) XXXX-XXXX
        formatted = `(${digits.slice(0, 2)}) ${digits.slice(2, 6)}-${digits.slice(6)}`;
    } else {
        // Celular: (DDD) 9XXXX-XXXX
        formatted = `(${digits.slice(0, 2)}) ${digits.slice(2, 7)}-${digits.slice(7)}`;
    }

    input.value = formatted;
}

/* ------------------------------------------------------------------
   TOAST DE NOTIFICAÇÃO
   Exibe um aviso flutuante no canto inferior direito da tela.
   ------------------------------------------------------------------ */

/**
 * Exibe um toast Bootstrap com a mensagem informada.
 *
 * @param {string} message - Texto a exibir no toast.
 * @param {string} [type="success"] - Tipo Bootstrap: success | danger | warning | info
 */
function showToast(message, type = "success") {
    // Remove toast anterior, se existir
    const existing = document.getElementById("appToast");
    if (existing) existing.remove();

    const bgClass = {
        success: "bg-success",
        danger:  "bg-danger",
        warning: "bg-warning text-dark",
        info:    "bg-info text-dark",
    }[type] || "bg-success";

    const html = `
        <div id="appToast" class="toast align-items-center text-white ${bgClass} border-0"
             role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto"
                        data-bs-dismiss="toast" aria-label="Fechar"></button>
            </div>
        </div>`;

    document.body.insertAdjacentHTML("beforeend", html);

    const toastEl = document.getElementById("appToast");
    const toast   = new bootstrap.Toast(toastEl, { delay: 3500 });
    toast.show();

    // Remove o elemento do DOM após ocultar
    toastEl.addEventListener("hidden.bs.toast", () => toastEl.remove());
}

/* ------------------------------------------------------------------
   INICIALIZAÇÃO GLOBAL
   ------------------------------------------------------------------ */
document.addEventListener("DOMContentLoaded", function () {
    // Ativa máscara de telefone em todos os campos marcados com data-mask="phone"
    document.querySelectorAll("[data-mask='phone']").forEach((el) => {
        el.addEventListener("input", function () { maskPhone(this); });
    });

    // Habilita tooltips Bootstrap em toda a aplicação
    const tooltipEls = document.querySelectorAll("[data-bs-toggle='tooltip']");
    tooltipEls.forEach((el) => new bootstrap.Tooltip(el));
});
