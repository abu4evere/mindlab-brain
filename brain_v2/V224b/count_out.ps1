$f = Get-ChildItem E:\mindlab\brain_v2\V224b\output -Recurse -File
"{0} {1}" -f $f.Count, ($f | Measure-Object Length -Sum).Sum
