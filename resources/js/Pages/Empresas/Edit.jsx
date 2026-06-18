import { useForm } from '@inertiajs/react'
import AppLayout from '@/Layouts/AppLayout'
import EmpresaForm from './EmpresaForm'

export default function Edit({ empresa, pertenencias_principales, rubros }) {
    const e = empresa

    const { data, setData, put, processing, errors } = useForm({
        nombre:                   e.nombre ?? '',
        id_pertenencia_principal: e.pertenencia_principal?.id ?? '',
        pertenencias_especificas: e.pertenencias_especificas?.map(p => p.id) ?? [],
        rubro: {
            id_rubro_principal:    e.rubro?.id_rubro_principal ?? '',
            id_rubros_adicionales: e.rubro?.id_rubros_adicionales ?? [],
        },
        financiero: {
            cotizacion_bolsa:          e.datos_financieros?.cotizacion_bolsa ?? false,
            resultado_neto_aproximado: e.datos_financieros?.resultado_neto_aproximado ?? '',
            url_pagina_financiera:     e.datos_financieros?.url_pagina_financiera ?? '',
        },
        descripcion: {
            descripcion:  e.descripcion?.descripcion ?? '',
            pagina_web:   e.descripcion?.pagina_web ?? '',
            imagen_logo:  e.descripcion?.imagen_logo ?? '',
            historia:     e.descripcion?.historia ?? '',
        },
        rrhh: {
            personas_rrhh:   e.rrhh?.personas_rrhh ?? '',
            pagina_linkedin: e.rrhh?.pagina_linkedin ?? '',
        },
        ubicaciones: e.ubicaciones?.map(u => ({
            ubicacion: u.ubicacion,
            latitud:   u.latitud ?? '',
            longitud:  u.longitud ?? '',
        })) ?? [],
    })

    function submit(ev) {
        ev.preventDefault()
        put(`/empresas/${e.id}`)
    }

    return (
        <AppLayout>
            <div className="mb-8">
                <div className="text-sm text-gray-400 mb-2">
                    <a href="/empresas" className="hover:text-blue-600">Empresas</a>
                    {' / '}
                    <a href={`/empresas/${e.id}`} className="hover:text-blue-600">{e.nombre}</a>
                    {' / Editar'}
                </div>
                <h1 className="text-2xl font-bold text-gray-900">Editar — {e.nombre}</h1>
            </div>

            <form onSubmit={submit}>
                <EmpresaForm
                    data={data}
                    setData={setData}
                    errors={errors}
                    pertenencias_principales={pertenencias_principales}
                    rubros={rubros}
                    submitLabel={processing ? 'Guardando...' : 'Guardar cambios'}
                    onCancel={() => window.history.back()}
                />
            </form>
        </AppLayout>
    )
}
