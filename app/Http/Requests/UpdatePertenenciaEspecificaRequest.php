<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;
use Illuminate\Validation\Rule;

class UpdatePertenenciaEspecificaRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        $idPrincipal = $this->input('id_pertenencia_principal')
            ?? $this->route('pertenencia_especifica')?->id_pertenencia_principal;

        return [
            'id_pertenencia_principal' => ['sometimes', 'integer', 'exists:pertenencia_principales,id'],
            'nombre'                   => [
                'sometimes', 'string', 'max:150',
                Rule::unique('pertenencia_especificas', 'nombre')
                    ->where('id_pertenencia_principal', $idPrincipal)
                    ->ignore($this->route('pertenencia_especifica')),
            ],
        ];
    }
}
