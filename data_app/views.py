from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import DailyData
import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.styles import Alignment
from django.contrib import messages


# Dashboard + formulaire + barre de recherche
def dashboard(request):
    group_key = request.POST.get("group_key") or request.GET.get("group_key") or ""
    data_key = request.POST.get("data_key") or request.GET.get("data_key") or ""
    success = False  # Variable pour le message

    if request.method == "POST":
        valeur1 = request.POST.get("valeur1")
        valeur2 = request.POST.get("valeur2")

        if valeur1 and valeur2:
            DailyData.objects.create(
                group_key=group_key,
                data_key=data_key,
                valeur1=valeur1,
                valeur2=valeur2
            )
            success = True  # Indiquer que l’enregistrement a réussi

    grouped_data = {}
    for obj in DailyData.objects.all().order_by("created_at"):
        key = (obj.group_key, obj.data_key)
        grouped_data.setdefault(key, []).append(obj)

    return render(request, "data_app/dashboard.html", {
        "grouped_data": grouped_data,
        "group_key": group_key,
        "data_key": data_key,
        "success": success,
    })

# Export Excel
def export_excel(request):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    group_pairs = (
        DailyData.objects
        .values_list('group_key', 'data_key')
        .distinct()
        .order_by('group_key', 'data_key')
    )

    for gk, dk in group_pairs:
        ws = wb.create_sheet(title=f"G{gk}_D{dk}")
        ws.append([f"PK {gk} | DCP {dk}"])
        ws.append(["Date", "Heure", "Nombre de coups", "Profondeur d'enfocement "])

        for col in range(1, 5):
            ws.cell(row=2, column=col).alignment = Alignment(horizontal='center')

        data_rows = DailyData.objects.filter(group_key=gk, data_key=dk).order_by("-created_at")  # dernières entrées en premier
        for d in data_rows:
            ws.append([
                d.created_at.strftime("%Y-%m-%d"),
                d.created_at.strftime("%H:%M:%S"),
                d.valeur1,
                d.valeur2,
            ])

        for column_cells in ws.columns:
            length = max(len(str(cell.value)) for cell in column_cells)
            ws.column_dimensions[get_column_letter(column_cells[0].column)].width = length + 2

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="historique.xlsx"'
    wb.save(response)
    return response