<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\SoftDeletes;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasOne;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Database\Eloquent\Relations\BelongsToMany;

class Empresa extends Model
{
    use SoftDeletes;

    protected $table = 'empresas';

    protected $fillable = [
        'nombre',
        'id_pertenencia_principal',
    ];

    // ─── Relaciones ───────────────────────────────────────────

    public function pertenenciaPrincipal(): BelongsTo
    {
        return $this->belongsTo(PertenenciaPrincipal::class, 'id_pertenencia_principal');
    }

    public function pertenenciasEspecificas(): BelongsToMany
    {
        return $this->belongsToMany(
            PertenenciaEspecifica::class,
            'empresa_pertenencia_especifica',
            'id_empresas',
            'id_pertenencia_especifica'
        );
    }

    public function rubros(): HasOne
    {
        return $this->hasOne(RubroEmpresa::class, 'id_empresas');
    }

    public function datosFinancieros(): HasOne
    {
        return $this->hasOne(DatosFinancierosEmpresa::class, 'id_empresas');
    }

    public function ubicaciones(): HasMany
    {
        return $this->hasMany(Ubicacion::class, 'id_empresas');
    }

    public function descripcion(): HasOne
    {
        return $this->hasOne(Descripcion::class, 'id_empresas');
    }

    public function rrhh(): HasOne
    {
        return $this->hasOne(Rrhh::class, 'id_empresas');
    }

    // ─── Scopes ───────────────────────────────────────────────

    public function scopePorRubro($query, int $idRubro)
    {
        return $query->whereHas('rubros', fn($q) =>
            $q->where('id_rubro_principal', $idRubro)
        );
    }

    public function scopePorPertenencia($query, int $idPertenencia)
    {
        return $query->where('id_pertenencia_principal', $idPertenencia);
    }

    public function scopeConTodo($query)
    {
        return $query->with([
            'pertenenciaPrincipal',
            'pertenenciasEspecificas',
            'rubros.rubroPrincipal',
            'datosFinancieros',
            'ubicaciones',
            'descripcion',
            'rrhh',
        ]);
    }
}
