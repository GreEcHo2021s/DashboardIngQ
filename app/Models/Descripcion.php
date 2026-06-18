<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Descripcion extends Model
{
    protected $table = 'descripciones';

    protected $fillable = [
        'id_empresas',
        'descripcion',
        'pagina_web',
        'imagen_logo',
        'historia',
        // historia almacena HTML completo generado por TipTap / Quill
        // Sanitizar con HTMLPurifier antes de guardar
    ];

    public function empresa(): BelongsTo
    {
        return $this->belongsTo(Empresa::class, 'id_empresas');
    }

    /**
     * Devuelve URL completa del logo (path relativo o URL externa)
     * Uso: $empresa->descripcion->logo_url
     */
    public function getLogoUrlAttribute(): ?string
    {
        if (is_null($this->imagen_logo)) {
            return null;
        }
        if (str_starts_with($this->imagen_logo, 'http')) {
            return $this->imagen_logo;
        }
        return asset('storage/' . $this->imagen_logo);
    }
}
