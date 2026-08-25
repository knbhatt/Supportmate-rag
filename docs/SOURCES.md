# Official source manuals

The markdown files in `docs/` were extracted and verified against these Dell publications. The PDFs themselves are not stored in the repository (Dell copyright).

| Laptop | Publication | Revision | Dell Support |
|---|---|---|---|
| XPS 13 9350 | XPS 13 9350 Owner's Manual | Rev. A03, July 2026 | https://www.dell.com/support/home/en-us/product-support/product/xps-13-9350-laptop/docs |
| Inspiron 15 3520 | Inspiron 15 3520 Service Manual | Rev. A06, July 2026 | https://www.dell.com/support/home/en-us/product-support/product/inspiron-15-3520-laptop/docs |

Every `**Source:**` line in `docs/` names a real chapter, section, and page from those manuals. The RAG pipeline copies those fields into chunk metadata and returns them as citations without waiting for the LLM to quote them.
