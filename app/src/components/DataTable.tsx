"use client";
import { useState, useMemo, useRef } from "react";
import { ChevronUp, ChevronDown, ChevronsUpDown } from "lucide-react";
import Pagination from "./Pagination";

export interface Column<T> {
  key: keyof T | string;
  label: string;
  sortable?: boolean;
  truncate?: boolean;
  width?: string;
  /**
   * Custom cell renderer.
   * @param row   The data row.
   * @param index The current **visual** row index (0-based, scoped to current page).
   *              Always reflects the displayed order after any user-driven sort,
   *              so use `index + 1` for a stable "visual rank" badge.
   */
  render?: (row: T, index: number) => React.ReactNode;
}

interface DataTableProps<T> {
  data: T[];
  columns: Column<T>[];
  pageSize?: number;
  defaultSortKey?: keyof T | string;
  defaultSortDir?: "asc" | "desc";
  onRowClick?: (row: T) => void;
}

export default function DataTable<T extends Record<string, any>>({
  data,
  columns,
  pageSize = 10,
  defaultSortKey,
  defaultSortDir = "asc",
  onRowClick
}: DataTableProps<T>) {
  const [sortKey, setSortKey] = useState<string | null>((defaultSortKey as string) || null);
  const [sortDir, setSortDir] = useState<"asc" | "desc">(defaultSortDir);
  const [currentPage, setCurrentPage] = useState(1);
  const containerRef = useRef<HTMLDivElement>(null);

  const handlePageChange = (newPage: number) => {
    setCurrentPage(newPage);
    if (containerRef.current) {
      containerRef.current.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  };

  const handleSort = (key: string) => {
    if (sortKey === key) {
      setSortDir(sortDir === "asc" ? "desc" : "asc");
    } else {
      setSortKey(key);
      setSortDir("asc");
    }
    // Reset to page 1 whenever sort changes so ranks stay coherent
    setCurrentPage(1);
  };

  const sortedData = useMemo(() => {
    if (!sortKey) return data;
    return [...data].sort((a, b) => {
      const aVal = a[sortKey];
      const bVal = b[sortKey];

      if (aVal == null && bVal == null) return 0;
      if (aVal == null) return sortDir === "asc" ? 1 : -1;
      if (bVal == null) return sortDir === "asc" ? -1 : 1;

      if (typeof aVal === "string" && typeof bVal === "string") {
        return sortDir === "asc" ? aVal.localeCompare(bVal) : bVal.localeCompare(aVal);
      }
      
      if (typeof aVal === "number" && typeof bVal === "number") {
        return sortDir === "asc" ? aVal - bVal : bVal - aVal;
      }

      if (aVal < bVal) return sortDir === "asc" ? -1 : 1;
      if (aVal > bVal) return sortDir === "asc" ? 1 : -1;
      return 0;
    });
  }, [data, sortKey, sortDir]);

  const totalPages = Math.ceil(sortedData.length / pageSize);
  const paginatedData = sortedData.slice((currentPage - 1) * pageSize, currentPage * pageSize);

  return (
    <div ref={containerRef} style={{ background: "var(--surface)", border: "1px solid var(--glass-border)", borderRadius: "var(--radius)", overflow: "hidden", boxShadow: "var(--shadow-sm)" }}>
      <div className="scroll-x">
        <table className="data-table">
          <thead>
            <tr>
              {columns.map((col) => (
                <th
                  key={String(col.key)}
                  style={{ width: col.width, cursor: col.sortable !== false ? "pointer" : "default" }}
                  onClick={() => col.sortable !== false && handleSort(String(col.key))}
                  aria-sort={
                    sortKey === String(col.key)
                      ? sortDir === "asc" ? "ascending" : "descending"
                      : "none"
                  }
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    {col.label}
                    {col.sortable !== false && (
                      <span style={{ color: sortKey === col.key ? "var(--green-mid)" : "var(--slate)", display: "flex" }}
                            aria-hidden="true">
                        {sortKey === col.key ? (
                          sortDir === "asc" ? <ChevronUp size={14} /> : <ChevronDown size={14} />
                        ) : (
                          <ChevronsUpDown size={14} style={{ opacity: 0.3 }} />
                        )}
                      </span>
                    )}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {paginatedData.length === 0 ? (
              <tr>
                <td colSpan={columns.length} style={{ textAlign: "center", padding: "3rem", color: "var(--slate)" }}>
                  No data available
                </td>
              </tr>
            ) : (
              paginatedData.map((row, i) => {
                const globalIndex = (currentPage - 1) * pageSize + i;
                return (
                  <tr
                    key={globalIndex}
                    onClick={() => onRowClick?.(row)}
                    onKeyDown={(e) => {
                      if (onRowClick && (e.key === "Enter" || e.key === " ")) {
                        e.preventDefault();
                        onRowClick(row);
                      }
                    }}
                    tabIndex={onRowClick ? 0 : undefined}
                    role={onRowClick ? "button" : undefined}
                    aria-label={onRowClick ? `Select row ${globalIndex + 1}` : undefined}
                    style={{ cursor: onRowClick ? "pointer" : "default", outline: "none" }}
                  >
                    {columns.map((col) => {
                      const content = col.render ? col.render(row, globalIndex) : row[String(col.key)];
                      return (
                        <td key={String(col.key)} className={col.truncate ? "truncate" : ""}>
                          {col.truncate && typeof content === "string" ? (
                            <div className="tooltip" style={{ display: "inline-block", maxWidth: "100%" }}>
                              {content}
                              <span className="tooltip-content">{content}</span>
                            </div>
                          ) : (
                            content
                          )}
                        </td>
                      );
                    })}
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {totalPages > 1 && (
        <div style={{ padding: "0 1.5rem 1.5rem", background: "var(--surface)" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "-0.5rem" }}>
            <span style={{ fontSize: "0.85rem", color: "var(--slate)", fontWeight: 500 }}>
              Showing {(currentPage - 1) * pageSize + 1} to {Math.min(currentPage * pageSize, sortedData.length)} of {sortedData.length} entries
            </span>
          </div>
          <Pagination 
            currentPage={currentPage}
            totalPages={totalPages}
            onPageChange={handlePageChange}
          />
        </div>
      )}
    </div>
  );
}
