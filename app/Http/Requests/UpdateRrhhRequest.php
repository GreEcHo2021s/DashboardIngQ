<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class UpdateRrhhRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        return [
            'pagina_linkedin' => ['sometimes', 'nullable', 'url', 'max:500'],
            'personas_rrhh'   => ['sometimes', 'nullable', 'integer', 'min:0'],
        ];
    }
}
