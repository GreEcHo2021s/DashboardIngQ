<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class UpdateEmpresaRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        return [
            'nombre'                          => ['sometimes', 'string', 'max:255'],
            'id_pertenencia_principal'        => ['sometimes', 'nullable', 'integer', 'exists:pertenencia_principales,id'],
            'pertenencias_especificas'        => ['sometimes', 'nullable', 'array'],
            'pertenencias_especificas.*'      => ['integer', 'exists:pertenencia_especificas,id'],

            'rubro.id_rubro_principal'        => ['sometimes', 'nullable', 'integer', 'exists:rubros,id'],
            'rubro.id_rubros_adicionales'     => ['sometimes', 'nullable', 'array'],
            'rubro.id_rubros_adicionales.*'   => ['integer', 'exists:rubros,id'],

            'financiero.cotizacion_bolsa'          => ['sometimes', 'nullable', 'boolean'],
            'financiero.resultado_neto_aproximado' => ['sometimes', 'nullable', 'numeric', 'min:0'],
            'financiero.url_pagina_financiera'     => ['sometimes', 'nullable', 'url', 'max:500'],

            'ubicaciones'                    => ['sometimes', 'nullable', 'array'],
            'ubicaciones.*.ubicacion'        => ['required_with:ubicaciones.*', 'string', 'max:255'],
            'ubicaciones.*.latitud'          => ['nullable', 'numeric', 'between:-90,90'],
            'ubicaciones.*.longitud'         => ['nullable', 'numeric', 'between:-180,180'],

            'descripcion.descripcion'        => ['sometimes', 'nullable', 'string', 'max:2000'],
            'descripcion.pagina_web'         => ['sometimes', 'nullable', 'url', 'max:500'],
            'descripcion.imagen_logo'        => ['sometimes', 'nullable', 'string', 'max:500'],
            'descripcion.historia'           => ['sometimes', 'nullable', 'string'],

            'rrhh.pagina_linkedin'           => ['sometimes', 'nullable', 'url', 'max:500'],
            'rrhh.personas_rrhh'             => ['sometimes', 'nullable', 'integer', 'min:0'],
        ];
    }
}
