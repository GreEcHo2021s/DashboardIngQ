<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('descripciones', function (Blueprint $table) {
            $table->id();
            $table->foreignId('id_empresas')
                  ->constrained('empresas')
                  ->onDelete('cascade');
            $table->text('descripcion')->nullable();       // Descripción corta/resumen
            $table->string('pagina_web', 500)->nullable();
            $table->string('imagen_logo', 500)->nullable(); // URL o path del logo
            $table->longText('historia')->nullable();
            // historia almacena HTML completo, generado por un editor tipo TipTap / Quill
            // Ejemplo: "<h2>Fundación</h2><p>En 1945...</p><img src='...'>"
            $table->timestamps();

            $table->unique('id_empresas'); // 1 descripción por empresa
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('descripciones');
    }
};
