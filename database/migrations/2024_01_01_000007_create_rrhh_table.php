<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('rrhh', function (Blueprint $table) {
            $table->id();
            $table->foreignId('id_empresas')
                  ->constrained('empresas')
                  ->onDelete('cascade');
            $table->string('pagina_linkedin', 500)->nullable();
            $table->unsignedInteger('personas_rrhh')->nullable();
            // personas_rrhh: cantidad de empleados aproximada
            $table->timestamps();

            $table->unique('id_empresas'); // 1 registro RRHH por empresa
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('rrhh');
    }
};
