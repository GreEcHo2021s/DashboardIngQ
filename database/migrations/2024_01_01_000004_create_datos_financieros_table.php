<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('datos_financieros_empresas', function (Blueprint $table) {
            $table->id();
            $table->foreignId('id_empresas')
                  ->constrained('empresas')
                  ->onDelete('cascade');
            $table->boolean('cotizacion_bolsa')->default(false);
            // Resultado neto en millones (USD u otra moneda referencial)
            $table->decimal('resultado_neto_aproximado', 15, 2)->nullable();
            $table->string('url_pagina_financiera', 500)->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('datos_financieros_empresas');
    }
};
