import { Navigate, useParams, useSearchParams } from 'react-router-dom'
import { useSchema } from '@/api/hooks'
import { NavTab } from '@/components/ui/tabs'
import { SessionsPage } from '@/features/sessions/SessionsPage'
import { SheetEditor } from './SheetEditor'

/** The tab that shows a configured dataset's sessions: the solver's output, not a sheet. */
export const ACTIVITIES_TAB = 'Activities'

function SectionLabel({ children }: { children: string }) {
  return (
    <span className="flex w-40 items-center text-xs font-semibold text-neutral-600 uppercase">
      {children}
    </span>
  )
}

/** One tab per sheet of the preset, taken from the dataset's schema. */
export function TablesPage({ datasetId }: { datasetId: number }) {
  const schema = useSchema(datasetId)
  const { sheet: sheetName } = useParams()
  const [search] = useSearchParams()

  if (schema.isPending) return <p>Loading tables…</p>
  if (schema.isError) return <p role="alert">Could not load the schema: {schema.error.message}</p>

  const sheets = schema.data.sheets.filter((s) => !s.export_only && !s.hidden && !s.import_only)
  const configured = schema.data.kind === 'configured'
  const showSessions = configured && sheetName === ACTIVITIES_TAB
  const current = sheets.find((s) => s.name === sheetName)
  if (!current && !showSessions) {
    const first = sheets[0]
    return first ? <Navigate to={`/datasets/${datasetId}/tables/${first.name}`} replace /> : null
  }

  const activities = configured && (
    <NavTab to={`/datasets/${datasetId}/tables/${ACTIVITIES_TAB}`} aria-selected={showSessions}>
      Activities
    </NavTab>
  )
  // One row per section, in the order the preset gives; a preset without sections has one row.
  const rows = sheets.reduce<{ section: string; sheets: typeof sheets }[]>((found, s) => {
    const last = found.at(-1)
    if (last && (last.section === s.section || !s.section)) last.sheets.push(s)
    else found.push({ section: s.section, sheets: [s] })
    return found
  }, [])
  const sectioned = rows.some((r) => r.section)

  return (
    <div className="flex flex-col gap-3">
      <nav aria-label="Tables" role="tablist" className="flex flex-col gap-1">
        {rows.map((row, i) => (
          <div key={row.section || i} role="presentation" className="flex flex-wrap gap-1">
            {sectioned && <SectionLabel>{row.section}</SectionLabel>}
            {row.sheets.map((s) => (
              <NavTab
                key={s.name}
                to={`/datasets/${datasetId}/tables/${s.name}`}
                aria-selected={s.name === current?.name}
              >
                {s.label || s.name}
              </NavTab>
            ))}
            {!sectioned && activities}
          </div>
        ))}
        {sectioned && activities && (
          <div role="presentation" className="flex flex-wrap gap-1">
            <SectionLabel>Timetable</SectionLabel>
            {activities}
          </div>
        )}
      </nav>
      {showSessions && <SessionsPage datasetId={datasetId} />}
      {current && (
        <SheetEditor
          key={current.name}
          datasetId={datasetId}
          sheet={current}
          highlightKey={search.get('find')}
        />
      )}
    </div>
  )
}
