<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class StoreDatosFinancierosRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        return [
            'cotizacion_bolsa'          => ['nullable', 'boolean'],
            'resultado_neto_aproximado' => ['nullable', 'numeric', 'min:0'],
            'url_pagina_financiera'     => ['nullable', 'url', 'max:500'],
        ];
    }
}
