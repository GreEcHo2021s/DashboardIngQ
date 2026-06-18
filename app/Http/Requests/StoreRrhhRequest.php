<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class StoreRrhhRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        return [
            'pagina_linkedin' => ['nullable', 'url', 'max:500'],
            'personas_rrhh'   => ['nullable', 'integer', 'min:0'],
        ];
    }
}
