<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class StoreDescripcionRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        return [
            'descripcion' => ['nullable', 'string', 'max:2000'],
            'pagina_web'  => ['nullable', 'url', 'max:500'],
            'imagen_logo' => ['nullable', 'string', 'max:500'],
            'historia'    => ['nullable', 'string'],
        ];
    }
}
