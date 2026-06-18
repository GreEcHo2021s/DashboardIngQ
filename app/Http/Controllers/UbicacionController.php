<?php

namespace App\Http\Controllers;

use App\Http\Requests\StoreUbicacionRequest;
use App\Http\Requests\UpdateUbicacionRequest;
use App\Http\Resources\UbicacionResource;
use App\Models\Empresa;
use App\Models\Ubicacion;

class UbicacionController extends Controller
{
    public function index(Empresa $empresa)
    {
        return UbicacionResource::collection($empresa->ubicaciones);
    }

    public function show(Empresa $empresa, Ubicacion $ubicacion)
    {
        abort_unless($ubicacion->id_empresas === $empresa->id, 404);

        return new UbicacionResource($ubicacion);
    }

    public function store(StoreUbicacionRequest $request, Empresa $empresa)
    {
        $ubicacion = $empresa->ubicaciones()->create($request->validated());

        return redirect()->back()->with('success', 'Ubicación agregada.');
    }

    public function update(UpdateUbicacionRequest $request, Empresa $empresa, Ubicacion $ubicacion)
    {
        abort_unless($ubicacion->id_empresas === $empresa->id, 404);

        $ubicacion->update($request->validated());

        return redirect()->back()->with('success', 'Ubicación actualizada.');
    }

    public function destroy(Empresa $empresa, Ubicacion $ubicacion)
    {
        abort_unless($ubicacion->id_empresas === $empresa->id, 404);

        $ubicacion->delete();

        return redirect()->back()->with('success', 'Ubicación eliminada.');
    }
}
