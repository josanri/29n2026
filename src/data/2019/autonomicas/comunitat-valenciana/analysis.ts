import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Comunitat Valenciana regional election of 28 de abril de 2019. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'unides-podem': [
    {
      title: 'Democracia directa: ILP más fáciles y referéndums',
      text:
        'Propone rebajar de 50.000 a 20.000 las firmas para las iniciativas legislativas populares y permitir referéndums en cualquier materia de competencia autonómica o municipal.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Auditoría de la corrupción y de la deuda',
      text:
        'Plantea una auditoría de la corrupción que investigue el dinero público de los últimos años y una auditoría ciudadana de la deuda de la Generalitat.',
      measureNumbers: [8, 821],
    },
    {
      title: 'Recuperar los departamentos de salud privatizados',
      text:
        'Quiere recuperar para la gestión pública y directa de la Conselleria de Sanidad los departamentos de salud privatizados, el llamado modelo Alzira.',
      measureNumbers: [163],
    },
    {
      title: 'Ley de comarcalización',
      text:
        'Promete aprobar una ley de comarcalización que cree entidades políticas y administrativas comarcales.',
      measureNumbers: [6],
    },
    {
      title: 'Transporte escolar gratuito y fin de la financiación a instituciones religiosas',
      text:
        'Propone garantizar el transporte escolar gratuito con atención a las familias sin recursos. También quiere eliminar la financiación pública y las exenciones fiscales a las instituciones religiosas.',
      measureNumbers: [90, 49],
    },
  ],
  'auna': [
    {
      title: 'Microcréditos públicos para emprendedores y pymes',
      text:
        'Propone un convenio entre la Administración, la Cámara de Comercio y las entidades financieras valencianas para dar microcréditos públicos. También una Oficina de Mediación Empresarial.',
      measureNumbers: [35, 36],
    },
    {
      title: 'Vivienda en alquiler para jóvenes',
      text:
        'Plantea promover vivienda de alquiler para la emancipación de los jóvenes, en condiciones favorables, y sumar al parque de alquiler las viviendas de la entidad pública EVha.',
      measureNumbers: [181, 182],
    },
    {
      title: 'Rehabilitación de viviendas y autoconsumo solar',
      text:
        'Propone ayudas e incentivos para rehabilitar viviendas en zonas degradadas y subvenciones para paneles solares de autoconsumo en viviendas y empresas.',
      measureNumbers: [184, 188],
    },
    {
      title: 'Mini-hospitales y cita online',
      text:
        'Promueve crear mini-hospitales, fomentar la cita online y el recordatorio por teléfono, y abrir unidades de rehabilitación en los hospitales.',
      measureNumbers: [145, 141, 142],
    },
    {
      title: 'Ayudas y ventajas fiscales para la natalidad',
      text:
        'Propone ayudas y ventajas fiscales que apoyen la natalidad y el cuidado responsable de los menores.',
      measureNumbers: [71],
    },
  ],
  'alter': [
    {
      title: 'Proceso constituyente republicano',
      text:
        'Propone abrir desde las Cortes un proceso constituyente republicano y recuperar la memoria histórica y democrática con una ley que se cumpla.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Laicidad: fuera los símbolos religiosos de los espacios educativos',
      text:
        'Plantea eliminar los símbolos religiosos de los espacios educativos y suprimir la ayuda pública a las confesiones religiosas.',
      measureNumbers: [10],
    },
    {
      title: 'Dación en pago',
      text:
        'Propone reconocer la dación en pago, que recoge la normativa europea, para evitar el doble castigo al deudor hipotecario.',
      measureNumbers: [36],
    },
    {
      title: 'Servicios públicos bucodentales',
      text:
        'Quiere incluir los servicios bucodentales públicos en el sistema sanitario valenciano.',
      measureNumbers: [51],
    },
    {
      title: 'Banca pública valenciana y plan contra el paro juvenil',
      text:
        'Plantea una ley autonómica que devuelva su finalidad social a las cajas de ahorro y cree una banca pública valenciana. Añade políticas contra el paro juvenil.',
      measureNumbers: [64, 73],
    },
  ],
  'vox': [
    {
      title: 'Devolver al Estado sanidad, educación, orden público y justicia',
      text:
        'Pide recentralizar las competencias de educación, sanidad, orden público y justicia, con una legislación educativa estatal y el profesorado de los centros públicos seleccionado y nombrado por el Estado. Propone además una comisión paritaria entre el Estado y la Generalitat para devolver competencias.',
      measureNumbers: [21, 13],
    },
    {
      title: 'Cheque escolar y cheque sanitario',
      text:
        'Plantea el cheque escolar desde la guardería hasta secundaria para que los padres elijan centro, y extender a toda la población el modelo MUFACE o un cheque sanitario, con libre elección entre lo público y lo privado.',
      measureNumbers: [12, 22, 14],
    },
    {
      title: 'Bajar o suprimir impuestos',
      text:
        'Propone bajar el IBI y los impuestos locales, suprimir patrimonio, sucesiones y donaciones, fijar un IRPF de tipo único, reducir Sociedades y eliminar cualquier impuesto a la electricidad solar, eólica o de biomasa de los particulares.',
      measureNumbers: [7, 20, 27],
    },
    {
      title: 'Una Generalitat más pequeña',
      text:
        'Quiere reducir a la mitad los altos cargos de la Consejería de Sanidad, fusionarla con la de Servicios Sociales y Familia, y privatizar o cerrar la corporación valenciana de medios de comunicación.',
      measureNumbers: [15, 16, 27],
    },
    {
      title: 'Trasvase del Ebro, tren a Canfranc y obras de Valencia',
      text:
        'Defiende un Plan Hidrológico Nacional con trasvase del Ebro, una vía férrea Valencia-Teruel hacia Canfranc, una variante Vinaròs-Castelló-Sagunt y el soterramiento del túnel pasante con el Parque Central.',
      measureNumbers: [26, 23, 24, 25],
    },
  ],
};
