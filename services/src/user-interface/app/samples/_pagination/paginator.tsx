import { Pagination, PaginationContent, PaginationItem, PaginationNext, PaginationPrevious } from "@/components/ui/pagination";
import { generatePaginationLinks } from "./page_generation";

type PaginatorProps = {
    currentPage: number;
    totalPages: number;
    onPageChange: (pageNumber: number) => void;
    showPreviousNext: boolean;
}

export default function Paginator({
    currentPage,
    totalPages,
    onPageChange,
    showPreviousNext,
}: PaginatorProps) {

    return (
        <Pagination>
            <PaginationContent>
                {showPreviousNext && totalPages ? (
                    <PaginationItem>
                        <PaginationPrevious
                            onClick={() => onPageChange(currentPage - 1)}
                            aria-disabled={currentPage <= 1}
                            tabIndex={currentPage <= 1 ? -1 : undefined}
                            className={
                                currentPage <= 1 ? "pointer-events-none opacity-50" : undefined
                            }
                            isActive={!(currentPage <= 1)}
                        />
                    </PaginationItem>
                ) : null}
                {generatePaginationLinks(currentPage, totalPages, onPageChange)}
                {showPreviousNext && totalPages ? (
                    <PaginationItem>
                        <PaginationNext
                            onClick={() => onPageChange(currentPage + 1)}
                            aria-disabled={currentPage > totalPages - 1}
                            tabIndex={currentPage > totalPages - 1 ? -1 : undefined}
                            className={
                                currentPage > totalPages - 1 ? "pointer-events-none opacity-50" : undefined
                            }
                            isActive={!(currentPage > totalPages - 1)}
                        />
                    </PaginationItem>
                ) : null}
            </PaginationContent>
        </Pagination>
    )
}
