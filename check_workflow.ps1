$token = "YOUR_GITHUB_TOKEN_HERE" # Replace with your actual token
$headers = @{
    Authorization = "token $token"
    Accept = "application/vnd.github.v3+json"
}

$workflowResponse = Invoke-RestMethod -Uri "https://api.github.com/repos/vasanthb21/cricket-chatbot/actions/runs" -Headers $headers -Method Get
If ($workflowResponse.workflow_runs.Count -gt 0) {
    $lastRun = $workflowResponse.workflow_runs[0]
    Write-Output "Status: $($lastRun.status)"
    Write-Output "Conclusion: $($lastRun.conclusion)"
    Write-Output "HTML URL: $($lastRun.html_url)"
} Else {
    Write-Output "No workflow runs found."
}
