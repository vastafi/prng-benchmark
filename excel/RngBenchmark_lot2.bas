Attribute VB_Name = "RngLot2"
Option Explicit
' Import: Alt+F11 > File > Import File... > RngBenchmark.bas.  Rulează RunAll (sau o metodă individual).
' Necesită Excel 365 / 2021+ pentru metodele RANDARRAY. Salvează workbook-ul într-un folder (ThisWorkbook.Path).
' O repetare = o matrice SIDE x SIDE = 2000 x 2000 = 4.000.000 valori (Excel are doar 1.048.576 rânduri pe coloană).
' Ordinea în fișier: pe rânduri (rândul 1, apoi rândul 2, ...).
' Output: <folder>\out\excel\<metoda>\rep_01.txt ... rep_50.txt (4.000.000 cifre fiecare) + timings.csv
' Test rapid: schimbă REPS la 2 și SIDE la 100 (=> 10.000 valori) înainte de prima rulare.

Private Const SIDE As Long = 2000
Private Const REP_FIRST As Long = 51
Private Const REPS As Long = 100
Private ws As Worksheet
Private tf As Integer
Private forceRegen As Boolean

Public Sub RunAllLot2()
    Dim names As Variant, i As Long, outDir As String
    outDir = ThisWorkbook.Path & Application.PathSeparator & "out_lot2" & Application.PathSeparator & "excel"
    MakeDirs outDir
    Application.ScreenUpdating = False
    Application.Calculation = xlCalculationManual
    Application.EnableEvents = False
    On Error Resume Next
    Application.DisplayAlerts = False: Worksheets("scratch").Delete: Application.DisplayAlerts = True
    On Error GoTo 0
    Set ws = Worksheets.Add(After:=Worksheets(Worksheets.Count)): ws.Name = "scratch"

    tf = FreeFile
    If Dir(outDir & Application.PathSeparator & "timings.csv") = "" Then
        Open outDir & Application.PathSeparator & "timings.csv" For Output As #tf
        Print #tf, "lang,method,rep,seed,seconds"
    Else
        Open outDir & Application.PathSeparator & "timings.csv" For Append As #tf   ' reluare: păstrează ce există
    End If

    names = Array("vba_rnd_int", "vba_wsf_randbetween", "formula_randbetween", "formula_int_rand", _
                  "formula_trunc_rand", "formula_randarray_int", "formula_int_randarray_float", _
                  "formula_randbetween_array", "vba_evaluate_randarray")
    For i = LBound(names) To UBound(names)
        RunMethod CStr(names(i)), outDir
        Debug.Print "[excel] " & names(i) & " ok"
    Next i
    Close #tf
    Application.Calculation = xlCalculationAutomatic
    Application.ScreenUpdating = True
    MsgBox "Gata: " & outDir
End Sub

' Regenereaza DOAR vba_rnd_int (suprascrie fisierele); apelati dupa corectarea seed-ului.
Public Sub RunRndIntLot2()
    Dim outDir As String
    outDir = ThisWorkbook.Path & Application.PathSeparator & "out_lot2" & Application.PathSeparator & "excel"
    forceRegen = True
    tf = 0                                   ' fara timings.csv (timpii in Sheet1!A1:A50)
    Set ws = Worksheets("scratch")
    RunMethod "vba_rnd_int", outDir
    forceRegen = False
    MsgBox "Gata vba_rnd_int"
End Sub

Private Sub RunMethod(ByVal m As String, ByVal outDir As String)
    Dim rep As Long, t0 As Double, dt As Double, seeded As Boolean, v As Variant, mdir As String
    mdir = outDir & Application.PathSeparator & m
    MakeDirs mdir
    seeded = (m = "vba_rnd_int")
    Dim fp As String, line As String, tries As Long
    For rep = REP_FIRST To REPS
        fp = mdir & Application.PathSeparator & "rep_" & Format(rep, "00") & ".txt"
        If Not forceRegen And FileSize(fp) = SIDE * SIDE Then GoTo NextRep      ' reluare: sare peste fișierele deja complete
        tries = 0
        Do
            t0 = Timer
            v = Generate(m, rep)          ' Variant 2D (1 To SIDE, 1 To SIDE)
            dt = Timer - t0
            line = ToLine(v)              ' "" dacă matricea conține erori (Evaluate poate întoarce #VALUE! uneori)
            tries = tries + 1
        Loop While Len(line) <> SIDE * SIDE And tries < 10
        If Len(line) <> SIDE * SIDE Then Err.Raise vbObjectError + 1, , "Generare esuata: " & m & " rep " & rep
        WriteRep fp, line
        If forceRegen Then ThisWorkbook.Worksheets("Sheet1").Cells(rep, 1).Value = dt
        If tf <> 0 Then Print #tf, "excel," & m & "," & rep & "," & IIf(seeded, CStr(rep), "NA") & "," & Replace(Format(dt, "0.000000"), ",", ".")
NextRep:
    Next rep
End Sub

Private Function Generate(ByVal m As String, ByVal rep As Long) As Variant
    Dim a() As Double, i As Long, j As Long, rng As Range, s As String
    Set rng = ws.Range("A1").Resize(SIDE, SIDE)
    s = SIDE & "," & SIDE
    Select Case m
    Case "vba_rnd_int"                         ' Rnd cu seed: Int(Rnd*10)
        ReDim a(1 To SIDE, 1 To SIDE)
        Rnd -rep                                   ' pe Mac Randomize ignora seed-ul; Rnd cu argument negativ il respecta
        For i = 1 To SIDE: For j = 1 To SIDE: a(i, j) = Int(Rnd * 10): Next j: Next i
        Generate = a
    Case "vba_wsf_randbetween"                 ' WorksheetFunction.RandBetween în buclă (foarte lent)
        ReDim a(1 To SIDE, 1 To SIDE)
        For i = 1 To SIDE: For j = 1 To SIDE: a(i, j) = Application.WorksheetFunction.RandBetween(0, 9): Next j: Next i
        Generate = a
    Case "formula_randbetween"                 ' =RANDBETWEEN(0,9)
        rng.Formula = "=RANDBETWEEN(0,9)": rng.Calculate: Generate = Freeze(rng)
    Case "formula_int_rand"                    ' =INT(RAND()*10)
        rng.Formula = "=INT(RAND()*10)": rng.Calculate: Generate = Freeze(rng)
    Case "formula_trunc_rand"                  ' =TRUNC(RAND()*10)
        rng.Formula = "=TRUNC(RAND()*10)": rng.Calculate: Generate = Freeze(rng)
    Case "formula_randarray_int"               ' =RANDARRAY(2000,2000,0,9,TRUE)
        ws.Range("A1").Formula2 = "=RANDARRAY(" & s & ",0,9,TRUE)": rng.Calculate: Generate = Freeze(rng)
    Case "formula_int_randarray_float"         ' =INT(RANDARRAY(2000,2000)*10)
        ws.Range("A1").Formula2 = "=INT(RANDARRAY(" & s & ")*10)": rng.Calculate: Generate = Freeze(rng)
    Case "formula_randbetween_array"           ' =RANDBETWEEN(SEQUENCE(..)*0,SEQUENCE(..)*0+9)
        ws.Range("A1").Formula2 = "=RANDBETWEEN(SEQUENCE(" & s & ")*0,SEQUENCE(" & s & ")*0+9)": rng.Calculate: Generate = Freeze(rng)
    Case "vba_evaluate_randarray"              ' Application.Evaluate fără a atinge foaia
        Generate = Application.Evaluate("INT(RANDARRAY(" & s & ")*10)")
    End Select
End Function

Private Function Freeze(ByVal rng As Range) As Variant
    Dim v As Variant
    v = rng.Value2
    rng.ClearContents
    Freeze = v
End Function

' matrice SIDE x SIDE -> un singur șir de SIDE*SIDE cifre (pe rânduri)
Private Function ToLine(ByVal v As Variant) As String
    Dim b() As Byte, i As Long, j As Long, k As Long, x As Variant
    ToLine = ""
    If Not IsArray(v) Then Exit Function
    ReDim b(0 To SIDE * SIDE - 1)
    For i = 1 To SIDE
        For j = 1 To SIDE
            x = v(i, j)
            If IsError(x) Then Exit Function
            If Not IsNumeric(x) Then Exit Function
            If x < 0 Or x > 9 Then Exit Function
            b(k) = 48 + CByte(x): k = k + 1
        Next j
    Next i
    ToLine = StrConv(b, vbUnicode)
End Function

Private Function FileSize(ByVal p As String) As Long
    On Error Resume Next
    FileSize = -1
    FileSize = FileLen(p)
End Function

Private Sub WriteRep(ByVal path As String, ByVal s As String)
    Dim f As Integer
    f = FreeFile
    Open path For Output As #f
    Print #f, s;            ' ; => fără newline la final
    Close #f
End Sub

Private Sub MakeDirs(ByVal p As String)
    Dim parts() As String, i As Long, cur As String
    parts = Split(p, Application.PathSeparator)
    cur = parts(0)
    For i = 1 To UBound(parts)
        cur = cur & Application.PathSeparator & parts(i)
        If Dir(cur, vbDirectory) = "" Then On Error Resume Next: MkDir cur: On Error GoTo 0
    Next i
End Sub

' --- Pentru workbook-urile generate de make_formula_workbook.py: câte o foaie pe repetare (rep_01..rep_50) ---
' Apelează: ExportSheets "template_randarray_int"   (după ce Excel a calculat, F9)
Public Sub ExportSheetsLot2(ByVal methodName As String)
    Dim mdir As String, c As Long, v As Variant, sh As Worksheet
    mdir = ThisWorkbook.Path & Application.PathSeparator & "out_lot2" & Application.PathSeparator & "excel" & Application.PathSeparator & methodName
    MakeDirs mdir
    For c = 1 To REPS
        Set sh = Worksheets("rep_" & Format(c, "00"))
        v = sh.Range("A1").Resize(SIDE, SIDE).Value2
        WriteRep mdir & Application.PathSeparator & "rep_" & Format(c, "00") & ".txt", ToLine(v)
    Next c
    MsgBox "Exportat " & methodName & " (" & REPS & " fisiere)"
End Sub
