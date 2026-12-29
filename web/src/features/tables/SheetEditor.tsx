import { useMemo, useState } from 'react'
import { ApiError } from '@/api/client'
import { useRowMutations, useTableRows } from '@/api/hooks'
import type { SheetDef } from '@/api/types'
import { DataTable, type CellValue } from '@/components/DataTable'
import { ErrorList } from '@/components/ErrorList'
import { InfoTip } from '@/components/ui/info'
import { buildColumns, emptyNeeds, inheritedOf, referencedSheets } from './columns'
import { EntryRow } from './EntryRow'
import { LookupProvider } from './lookup'
import { useRefNames, useRefOptions, useRefRows } from './useRefOptions'

interface Props {
  datasetId: number
  sheet: SheetDef
  highlightKey?: string | null
}

export function SheetEditor({ datasetId, sheet, highlightKey }: Props) {
  const page = useTableRows(datasetId, sheet.name)
  const mutations = useRowMutations(datasetId, sheet.name)
  const refSheets = useMemo(() => referencedSheets(sheet), [sheet])
  const options = useRefOptions(datasetId, refSheets)
  const names = useRefNames(datasetId, refSheets)
  const refRows = useRefRows(datasetId, refSheets)
  const [problem, setProblem] = useState<ApiError | null>(null)

  const columns = useMemo(
    () => buildColumns(page.data?.headers ?? [], sheet, options, {}, names),
    [page.data?.headers, sheet, options, names],
  )
  const rows = useMemo(
    () =>
      (page.data?.rows ?? []).map((r) => ({
        key: r.key,
        values: r.values as Record<string, CellValue>,
        inherited: inheritedOf(sheet, r.values, refRows),
      })),
    [page.data?.rows, sheet, refRows],
  )

  // A time column offers minute steps taken from the times it already holds.
  const shown = columns.map((c) =>
    c.kind === 'time' ? { ...c, options: rows.map((r) => String(r.values[c.id] ?? '')) } : c,
  )

  if (page.isPending) return <p>Loading {sheet.label || sheet.name}…</p>
  if (page.isError)
    return (
      <p role="alert">
        Could not load {sheet.name}: {page.error.message}
      </p>
    )

  const missing = rows.length === 0 ? emptyNeeds(sheet, options) : []

  const guard = async <T,>(run: () => Promise<T>): Promise<T> => {
    try {
      const result = await run()
      setProblem(null)
      return result
    } catch (error) {
      setProblem(error instanceof ApiError ? error : new ApiError(0, 'error', String(error)))
      throw error
    }
  }

  return (
    <LookupProvider datasetId={datasetId}>
      <div className="flex flex-col gap-3">
        <h2 className="flex items-center gap-2 text-base font-semibold">
          {sheet.label || sheet.name}
          {sheet.help && (
            <InfoTip
              about={`the ${sheet.label || sheet.name} table`}
              info={{ help: sheet.help, facts: [] }}
            />
          )}
        </h2>
        {problem && (
          <ErrorList
            title={problem.message}
            errors={problem.details.length ? problem.details : [{ message: problem.message }]}
          />
        )}
        {missing.length > 0 && (
          <p role="note" className="text-sm text-neutral-700">
            Fill {missing.join(' or ')} first: {sheet.label || sheet.name} refers to{' '}
            {missing.length === 1 ? 'it' : 'them'}.
          </p>
        )}
        <DataTable
          label={sheet.label || sheet.name}
          columns={shown}
          rows={rows}
          highlightKey={highlightKey}
          renderEntry={({ template }) => (
            <EntryRow
              key={sheet.name}
              label={sheet.label || sheet.name}
              columns={shown}
              template={template}
              hasActions
              onSubmit={(values) => guard(() => mutations.create.mutateAsync(values))}
            />
          )}
          onEdit={(key, column, value) =>
            guard(() => mutations.update.mutateAsync({ key, values: { [column]: value } }))
          }
          onDelete={(key) => guard(() => mutations.remove.mutateAsync(key))}
        />
      </div>
    </LookupProvider>
  )
}
