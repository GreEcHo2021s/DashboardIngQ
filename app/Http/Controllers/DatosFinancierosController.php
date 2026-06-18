<?php

namespace App\Http\Controllers;

use App\Http\Requests\StoreDatosFinancierosRequest;
use App\Http\Requests\UpdateDatosFinancierosRequest;
use App\Http\Resources\DatosFinancierosResource;
use App\Models\DatosFinancierosEmpresa;
use App\Models\Empresa;

class DatosFinancierosController extends Controller
{
    public function show(Empresa $empresa)
    {
        return new DatosFinancierosResource($empresa->datosFinancieros);
    }

    public function store(StoreDatosFinancierosRequest $request, Empresa $empresa)
    {
        $empresa->datosFinancieros()->updateOrCreate(
            ['id_empresas' => $empresa->id],
            $request->validated()
        );

        return redirect()->back()->with('success', 'Datos financieros guardados.');
    }

    public function update(UpdateDatosFinancierosRequest $request, Empresa $empresa)
    {
        $empresa->datosFinancieros()->updateOrCreate(
            ['id_empresas' => $empresa->id],
            $request->validated()
        );

        return redirect()->back()->with('success', 'Datos financieros actualizados.');
    }

    public function destroy(Empresa $empresa)
    {
        $empresa->datosFinancieros?->delete();

        return redirect()->back()->with('success', 'Datos financieros eliminados.');
    }
}
