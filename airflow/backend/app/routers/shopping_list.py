from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database.db import get_db
from ..services.shopping_list_service import generate_shopping_list, export_to_pdf, export_to_excel
from ..dependencies import get_current_user
from typing import Dict, Any

router = APIRouter(
    prefix="/shopping-list",
    tags=["Liste de Courses"]
)

@router.get("/")
def get_shopping_list(
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Récupère la liste de courses basée sur le dernier plan alimentaire généré.
    """
    try:
        # Pour l'instant, générer une liste basique
        # TODO: Récupérer le dernier plan de l'utilisateur
        plan_data = {"days": []}  # Placeholder
        shopping_list = generate_shopping_list(plan_data, db)
        return shopping_list
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la génération de la liste: {str(e)}"
        )

@router.get("/export/pdf")
def export_shopping_list_pdf(
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Exporte la liste de courses en PDF.
    """
    try:
        plan_data = {"days": []}  # Placeholder
        pdf_data = export_to_pdf(plan_data)
        from fastapi.responses import Response
        return Response(
            content=pdf_data,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=liste_de_courses.pdf"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'export PDF: {str(e)}"
        )

@router.get("/export/excel")
def export_shopping_list_excel(
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Exporte la liste de courses en Excel.
    """
    try:
        plan_data = {"days": []}  # Placeholder
        excel_data = export_to_excel(plan_data)
        from fastapi.responses import Response
        return Response(
            content=excel_data,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=liste_de_courses.xlsx"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'export Excel: {str(e)}"
        )