import { useForm } from '@inertiajs/react'
import AppLayout from '@/Layouts/AppLayout'
import EmpresaForm from './EmpresaForm'

export default function Create({ pertenencias_principales, rubros }) {
    const { data, setData, post, processing, errors } = useForm({
        nombre: '',
        id_pertenencia_principal: '',
        pertenencias_especificas: [],
        rubro: { id_rubro_principal: '', id_rubros_adicionales: [] },
        financiero: { cotizacion_bolsa: false, resultado_neto_aproximado: '', url_pagina_financiera: '' },
        descripcion: { descripcion: '', pagina_web: '', imagen_logo: '', historia: '' },
        rrhh: { personas_rrhh: '', pagina_linkedin: '' },
        ubicaciones: [],
    })

    function submit(e) {
        e.preventDefault()
        post('/empresas')
    }

    return (
        <AppLayout>
            <div className="mb-8">
                <div className="text-sm text-gray-400 mb-2">
                    <a href="/empresas" className="hover:text-blue-600">Empresas</a> / Nueva empresa
                </div>
                <h1 className="text-2xl font-bold text-gray-900">Nueva empresa</h1>
            </div>

            <form onSubmit={submit}>
                <EmpresaForm
                    data={data}
                    setData={setData}
                    errors={errors}
                    pertenencias_principales={pertenencias_principales}
                    rubros={rubros}
                    submitLabel={processing ? 'Guardando...' : 'Crear empresa'}
                    onCancel={() => window.history.back()}
                />
            </form>
        </AppLayout>
    )
}
