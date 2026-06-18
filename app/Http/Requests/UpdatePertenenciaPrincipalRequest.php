<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;
use Illuminate\Validation\Rule;

class UpdatePertenenciaPrincipalRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        return [
            'nombre' => [
                'sometimes', 'string', 'max:100',
                Rule::unique('pertenencia_principales', 'nombre')->ignore($this->route('pertenencia_principal')),
            ],
        ];
    }
}
