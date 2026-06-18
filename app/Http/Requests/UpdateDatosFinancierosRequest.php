<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class UpdateDatosFinancierosRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        return [
            'cotizacion_bolsa'          => ['sometimes', 'nullable', 'boolean'],
            'resultado_neto_aproximado' => ['sometimes', 'nullable', 'numeric', 'min:0'],
            'url_pagina_financiera'     => ['sometimes', 'nullable', 'url', 'max:500'],
        ];
    }
}
