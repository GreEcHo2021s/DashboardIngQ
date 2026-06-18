<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        // Catálogo de rubros (ej: Petroquímica, Minería, Agro, etc.)
        Schema::create('rubros', function (Blueprint $table) {
            $table->id();
            $table->string('nombre', 150);
            $table->timestamps();
        });

        // Relación empresa ↔ rubros
        // id_rubro_principal: FK al rubro principal de la empresa
        // id_rubros_adicionales: JSON con array de ids de rubros secundarios [2, 5, 8]
        Schema::create('rubros_empresas', function (Blueprint $table) {
            $table->id();
            $table->foreignId('id_empresas')
                  ->constrained('empresas')
                  ->onDelete('cascade');
            $table->foreignId('id_rubro_principal')
                  ->constrained('rubros')
                  ->onDelete('restrict');
            $table->json('id_rubros_adicionales')->nullable();
            // Ejemplo de valor: [3, 7, 12]
            $table->timestamps();

            $table->unique('id_empresas'); // Una empresa tiene un solo registro de rubros
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('rubros_empresas');
        Schema::dropIfExists('rubros');
    }
};
