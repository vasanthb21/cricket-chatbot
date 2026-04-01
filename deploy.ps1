$token = "YOUR_GITHUB_TOKEN_HERE" # Replace with your actual token
$headers = @{
    Authorization = "token $token"
    Accept = "application/vnd.github.v3+json"
}

try {
    $userResponse = Invoke-RestMethod -Uri "https://api.github.com/user" -Headers $headers -Method Get
    $username = $userResponse.login
    Write-Output "Got User: $username"
} catch {
    Write-Output "Failed to get user details"
    exit 1
}

$body = @{
    name = "cricket-chatbot"
    description = "Cricket Chatbot with offline Knowledge Base"
    private = $false
} | ConvertTo-Json

try {
    $repoResponse = Invoke-RestMethod -Uri "https://api.github.com/user/repos" -Headers $headers -Method Post -Body $body
    Write-Output "Created Repository: $($repoResponse.html_url)"
} catch {
    Write-Output "Repository might already exist or creation failed."
}

try {
    git remote remove origin 2>$null
    $remoteUrl = "https://${username}:${token}@github.com/${username}/cricket-chatbot.git"
    git remote add origin $remoteUrl
    git branch -M main
    git push -u origin main
    Write-Output "Successfully pushed to GitHub!"
} catch {
    Write-Output "Failed to push code"
}
