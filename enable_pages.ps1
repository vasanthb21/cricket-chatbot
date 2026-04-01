$token = "YOUR_GITHUB_TOKEN_HERE" # Replace with your actual token
$headers = @{
    Authorization = "token $token"
    Accept = "application/vnd.github+json"
    "X-GitHub-Api-Version" = "2022-11-28"
}

$body = @{
    build_type = "workflow"
} | ConvertTo-Json

try {
    # Check if Pages is configured
    $pages = Invoke-RestMethod -Uri "https://api.github.com/repos/vasanthb21/cricket-chatbot/pages" -Headers $headers -Method Get
    Write-Output "Pages already exist. Updating..."
    Invoke-RestMethod -Uri "https://api.github.com/repos/vasanthb21/cricket-chatbot/pages" -Headers $headers -Method Put -Body $body
} catch {
    Write-Output "Pages not configured yet. Creating..."
    try {
        Invoke-RestMethod -Uri "https://api.github.com/repos/vasanthb21/cricket-chatbot/pages" -Headers $headers -Method Post -Body $body
        Write-Output "Successfully enabled Github Pages!"
    } catch {
        Write-Output "Failed to configure pages via API: $($_.Exception.Message)"
    }
}
