$token = "YOUR_GITHUB_TOKEN_HERE" # Replace with your actual token
$headers = @{
    Authorization = "token $token"
    Accept = "application/vnd.github.v3+json"
}
$url = "https://api.github.com/repos/vasanthb21/cricket-chatbot/actions/runs/23661042391/jobs"
$jobsResponse = Invoke-RestMethod -Uri $url -Headers $headers -Method Get

foreach ($job in $jobsResponse.jobs) {
    if ($job.conclusion -eq "failure") {
        Write-Output "Job Failed: $($job.name)"
        foreach ($step in $job.steps) {
            if ($step.conclusion -eq "failure") {
                Write-Output "Step Failed: $($step.name)"
            }
        }
    }
}
