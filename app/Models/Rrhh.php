<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Rrhh extends Model
{
    protected $table = 'rrhh';

    protected $fillable = [
        'id_empresas',
        'pagina_linkedin',
        'personas_rrhh',
    ];

    protected $casts = [
        'personas_rrhh' => 'integer',
    ];

    public function empresa(): BelongsTo
    {
        return $this->belongsTo(Empresa::class, 'id_empresas');
    }

    /**
     * Dotación formateada con separador de miles
     * Uso: $empresa->rrhh->dotacion_formateada
     */
    public function getDotacionFormateadaAttribute(): string
    {
        if (is_null($this->personas_rrhh)) {
            return 'N/D';
        }
        return number_format($this->personas_rrhh, 0, ',', '.');
    }
}
