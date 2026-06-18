<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class UpdateUbicacionRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        return [
            'ubicacion' => ['sometimes', 'string', 'max:255'],
            'latitud'   => ['sometimes', 'nullable', 'numeric', 'between:-90,90'],
            'longitud'  => ['sometimes', 'nullable', 'numeric', 'between:-180,180'],
        ];
    }
}
