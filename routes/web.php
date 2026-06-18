<?php

use App\Http\Controllers\EmpresaController;
use App\Http\Controllers\UbicacionController;
use App\Http\Controllers\DatosFinancierosController;
use App\Http\Controllers\DescripcionController;
use App\Http\Controllers\RrhhController;
use Illuminate\Support\Facades\Route;

Route::redirect('/', '/empresas');

Route::resource('empresas', EmpresaController::class);

Route::prefix('empresas/{empresa}')->name('empresas.')->group(function () {
    Route::post('ubicaciones',              [UbicacionController::class, 'store'])->name('ubicaciones.store');
    Route::put('ubicaciones/{ubicacion}',   [UbicacionController::class, 'update'])->name('ubicaciones.update');
    Route::delete('ubicaciones/{ubicacion}',[UbicacionController::class, 'destroy'])->name('ubicaciones.destroy');

    Route::post('financiero',  [DatosFinancierosController::class, 'store'])->name('financiero.store');
    Route::put('financiero',   [DatosFinancierosController::class, 'update'])->name('financiero.update');
    Route::delete('financiero',[DatosFinancierosController::class, 'destroy'])->name('financiero.destroy');

    Route::post('descripcion',  [DescripcionController::class, 'store'])->name('descripcion.store');
    Route::put('descripcion',   [DescripcionController::class, 'update'])->name('descripcion.update');
    Route::delete('descripcion',[DescripcionController::class, 'destroy'])->name('descripcion.destroy');

    Route::post('rrhh',  [RrhhController::class, 'store'])->name('rrhh.store');
    Route::put('rrhh',   [RrhhController::class, 'update'])->name('rrhh.update');
    Route::delete('rrhh',[RrhhController::class, 'destroy'])->name('rrhh.destroy');
});
