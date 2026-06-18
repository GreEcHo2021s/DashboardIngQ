<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class UpdateDescripcionRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        return [
            'descripcion' => ['sometimes', 'nullable', 'string', 'max:2000'],
            'pagina_web'  => ['sometimes', 'nullable', 'url', 'max:500'],
            'imagen_logo' => ['sometimes', 'nullable', 'string', 'max:500'],
            'historia'    => ['sometimes', 'nullable', 'string'],
        ];
    }
}
