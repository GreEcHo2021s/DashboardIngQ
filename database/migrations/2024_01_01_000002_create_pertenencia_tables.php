<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        // Tabla de pertenencias principales (ej: Privada nacional, Estatal, Multinacional)
        Schema::create('pertenencia_principales', function (Blueprint $table) {
            $table->id();
            $table->string('nombre', 100);
            $table->timestamps();
        });

        // Tabla de pertenencias específicas (ej: Subsidiaria, Joint Venture, Cooperativa)
        Schema::create('pertenencia_especificas', function (Blueprint $table) {
            $table->id();
            $table->foreignId('id_pertenencia_principal')
                  ->constrained('pertenencia_principales')
                  ->onDelete('restrict');
            $table->string('nombre', 150);
            $table->timestamps();
        });

        // Ahora que existe pertenencia_principales, agrego la FK a empresas
        Schema::table('empresas', function (Blueprint $table) {
            $table->foreign('id_pertenencia_principal')
                  ->references('id')
                  ->on('pertenencia_principales')
                  ->onDelete('set null');
        });

        // Pivot: empresa ↔ pertenencias específicas (many-to-many)
        Schema::create('empresa_pertenencia_especifica', function (Blueprint $table) {
            $table->id();
            $table->foreignId('id_empresas')
                  ->constrained('empresas')
                  ->onDelete('cascade');
            $table->foreignId('id_pertenencia_especifica')
                  ->constrained('pertenencia_especificas')
                  ->onDelete('cascade');
            $table->timestamps();

            $table->unique(['id_empresas', 'id_pertenencia_especifica'], 'emp_pert_esp_unique');
        });
    }

    public function down(): void
    {
        Schema::table('empresas', function (Blueprint $table) {
            $table->dropForeign(['id_pertenencia_principal']);
        });

        Schema::dropIfExists('empresa_pertenencia_especifica');
        Schema::dropIfExists('pertenencia_especificas');
        Schema::dropIfExists('pertenencia_principales');
    }
};
