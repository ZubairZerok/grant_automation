"use client";

import React from "react";
import { motion } from "framer-motion";
import { ChevronLeft, ChevronRight } from "lucide-react";

interface PaginationProps {
  currentPage: number;
  totalPages: number;
  onPageChange: (page: number) => void;
  siblingCount?: number;
  disabled?: boolean;
}

export default function Pagination({ 
  currentPage, 
  totalPages, 
  onPageChange,
  siblingCount = 1,
  disabled = false
}: PaginationProps) {
  if (totalPages <= 1) return null;

  // Generate page numbers to display
  const getPageNumbers = () => {
    const totalNumbers = siblingCount * 2 + 3; // siblings + first + last + current
    const totalBlocks = totalNumbers + 2; // + 2 for ellipses

    if (totalPages <= totalBlocks) {
      return Array.from({ length: totalPages }, (_, i) => i + 1);
    }

    const leftSiblingIndex = Math.max(currentPage - siblingCount, 1);
    const rightSiblingIndex = Math.min(currentPage + siblingCount, totalPages);

    const showLeftEllipsis = leftSiblingIndex > 2;
    const showRightEllipsis = rightSiblingIndex < totalPages - 2;

    const firstPageIndex = 1;
    const lastPageIndex = totalPages;

    if (!showLeftEllipsis && showRightEllipsis) {
      const leftItemCount = 3 + 2 * siblingCount;
      const leftRange = Array.from({ length: leftItemCount }, (_, i) => i + 1);
      return [...leftRange, "...", totalPages];
    }

    if (showLeftEllipsis && !showRightEllipsis) {
      const rightItemCount = 3 + 2 * siblingCount;
      const rightRange = Array.from({ length: rightItemCount }, (_, i) => totalPages - rightItemCount + i + 1);
      return [firstPageIndex, "...", ...rightRange];
    }

    if (showLeftEllipsis && showRightEllipsis) {
      const middleRange = Array.from({ length: rightSiblingIndex - leftSiblingIndex + 1 }, (_, i) => leftSiblingIndex + i);
      return [firstPageIndex, "...", ...middleRange, "...", lastPageIndex];
    }

    return [];
  };

  const pages = getPageNumbers();

  return (
    <motion.nav 
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      style={{ 
        display: "flex", 
        justifyContent: "center", 
        alignItems: "center", 
        gap: "6px", 
        marginTop: "1.5rem",
        flexWrap: "wrap"
      }}
    >
      {/* Previous Button */}
      <button
        onClick={() => { if (!disabled) { onPageChange(currentPage - 1); window.scrollTo({ top: 0, behavior: "smooth" }); } }}
        disabled={disabled || currentPage === 1}
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          width: "36px",
          height: "36px",
          borderRadius: "var(--radius-sm)",
          border: "1px solid var(--glass-border)",
          background: currentPage === 1 ? "transparent" : "var(--surface)",
          color: currentPage === 1 ? "var(--slate-light)" : "var(--slate-dark)",
          cursor: currentPage === 1 ? "not-allowed" : "pointer",
          transition: "all 0.2s var(--ease)",
          opacity: currentPage === 1 ? 0.5 : 1,
        }}
        className={currentPage !== 1 ? "hover-lift" : ""}
      >
        <ChevronLeft size={16} />
      </button>

      {/* Page Numbers */}
      {pages.map((page, index) => {
        if (page === "...") {
          return (
            <span 
              key={`ellipsis-${index}`} 
              style={{ 
                display: "flex", 
                alignItems: "center", 
                justifyContent: "center",
                width: "36px", 
                height: "36px", 
                color: "var(--slate)",
                fontSize: "0.85rem",
                fontWeight: 600
              }}
            >
              &hellip;
            </span>
          );
        }

        const isCurrent = page === currentPage;

        return (
          <button
            key={`page-${page}`}
            disabled={disabled}
            onClick={() => {
                if (!disabled && !isCurrent) {
                    onPageChange(page as number);
                    window.scrollTo({ top: 0, behavior: "smooth" });
                }
            }}
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              width: "36px",
              height: "36px",
              borderRadius: "var(--radius-sm)",
              border: isCurrent ? "1px solid var(--green-mid)" : "1px solid var(--glass-border)",
              background: isCurrent ? "var(--green-mid)" : "var(--surface)",
              color: isCurrent ? "white" : "var(--slate-dark)",
              fontWeight: isCurrent ? 800 : 600,
              fontSize: "0.85rem",
              cursor: isCurrent ? "default" : "pointer",
              transition: "all 0.2s var(--ease)",
              boxShadow: isCurrent ? "0 4px 12px rgba(5, 150, 105, 0.25)" : "none",
            }}
            className={!isCurrent ? "hover-lift" : ""}
          >
            {page}
          </button>
        );
      })}

      {/* Next Button */}
      <button
        onClick={() => { if (!disabled) { onPageChange(currentPage + 1); window.scrollTo({ top: 0, behavior: "smooth" }); } }}
        disabled={disabled || currentPage === totalPages}
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          width: "36px",
          height: "36px",
          borderRadius: "var(--radius-sm)",
          border: "1px solid var(--glass-border)",
          background: currentPage === totalPages ? "transparent" : "var(--surface)",
          color: currentPage === totalPages ? "var(--slate-light)" : "var(--slate-dark)",
          cursor: currentPage === totalPages ? "not-allowed" : "pointer",
          transition: "all 0.2s var(--ease)",
          opacity: currentPage === totalPages ? 0.5 : 1,
        }}
        className={currentPage !== totalPages ? "hover-lift" : ""}
      >
        <ChevronRight size={16} />
      </button>
    </motion.nav>
  );
}
