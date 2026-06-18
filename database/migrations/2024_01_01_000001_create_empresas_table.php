<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('empresas', function (Blueprint $table) {
            $table->id();
            $table->string('nombre', 255);
            $table->unsignedBigInteger('id_pertenencia_principal')->nullable();
            $table->timestamps();
            $table->softDeletes();

            // FK se agrega después de crear pertenencia_principales
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('empresas');
    }
};
