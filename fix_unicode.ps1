# Fix unicode symbols in Python files
$files = @("backend/chatbot_model.py", "backend/app.py", "backend/train_model.py")

foreach ($file in $files) {
    if (Test-Path $file) {
        (Get-Content $file) -replace '✅', '[SUCCESS]' -replace '⚠️', '[WARNING]' -replace '\\u2705', '[SUCCESS]' -replace '\\u26a0\\ufe0f', '[WARNING]' | Set-Content $file -Encoding UTF8
        Write-Host "Fixed: $file"
    }
}
Write-Host "✅ Unicode fixes applied!" -ForegroundColor Green