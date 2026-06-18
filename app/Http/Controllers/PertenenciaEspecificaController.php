<?php

namespace App\Http\Controllers;

use App\Http\Requests\StorePertenenciaEspecificaRequest;
use App\Http\Requests\UpdatePertenenciaEspecificaRequest;
use App\Http\Resources\PertenenciaEspecificaResource;
use App\Models\PertenenciaEspecifica;
use Inertia\Inertia;

class PertenenciaEspecificaController extends Controller
{
    public function index()
    {
        return Inertia::render('Pertenencias/Especificas/Index', [
            'pertenencias' => PertenenciaEspecificaResource::collection(
                PertenenciaEspecifica::with('principal')->orderBy('nombre')->get()
            ),
        ]);
    }

    public function show(PertenenciaEspecifica $pertenenciaEspecifica)
    {
        return new PertenenciaEspecificaResource($pertenenciaEspecifica->load('principal'));
    }

    public function store(StorePertenenciaEspecificaRequest $request)
    {
        PertenenciaEspecifica::create($request->validated());

        return redirect()->back()->with('success', 'Pertenencia específica creada.');
    }

    public function update(UpdatePertenenciaEspecificaRequest $request, PertenenciaEspecifica $pertenenciaEspecifica)
    {
        $pertenenciaEspecifica->update($request->validated());

        return redirect()->back()->with('success', 'Pertenencia específica actualizada.');
    }

    public function destroy(PertenenciaEspecifica $pertenenciaEspecifica)
    {
        $pertenenciaEspecifica->delete();

        return redirect()->back()->with('success', 'Pertenencia específica eliminada.');
    }
}
