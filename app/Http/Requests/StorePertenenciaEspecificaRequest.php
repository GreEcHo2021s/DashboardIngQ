<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;
use Illuminate\Validation\Rule;

class StorePertenenciaEspecificaRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        return [
            'id_pertenencia_principal' => ['required', 'integer', 'exists:pertenencia_principales,id'],
            'nombre'                   => [
                'required', 'string', 'max:150',
                Rule::unique('pertenencia_especificas', 'nombre')
                    ->where('id_pertenencia_principal', $this->input('id_pertenencia_principal')),
            ],
        ];
    }
}
