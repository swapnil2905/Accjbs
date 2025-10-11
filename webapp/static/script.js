$(document).ready(function() {
    $('#searchForm').on('submit', function(e) {
        e.preventDefault();
        
        // Get selected job sites
        const selectedSites = [];
        $('input[type=checkbox]:checked').each(function() {
            selectedSites.push($(this).val());
        });

        // Show loading spinner
        $('#loading').show();
        $('#results').empty();

        // Prepare search data
        const searchData = {
            sites: selectedSites,
            search_term: $('#search_term').val(),
            location: $('#location').val(),
            results_wanted: parseInt($('#results_wanted').val()),
            hours_old: 24
        };

        // Make API call
        $.ajax({
            url: '/search',
            method: 'POST',
            contentType: 'application/json',
            data: JSON.stringify(searchData),
            success: function(response) {
                $('#loading').hide();
                
                if (response.status === 'success') {
                    displayResults(response.data);
                } else {
                    showError('An error occurred while searching for jobs.');
                }
            },
            error: function(xhr) {
                $('#loading').hide();
                showError('Failed to connect to the server. Please try again.');
            }
        });
    });
});

function displayResults(jobs) {
    const resultsDiv = $('#results');
    
    if (jobs.length === 0) {
        resultsDiv.html('<div class="alert alert-info">No jobs found matching your criteria.</div>');
        return;
    }

    jobs.forEach(job => {
        const salaryInfo = job.min_amount && job.max_amount ? 
            `${job.interval}: $${job.min_amount.toLocaleString()} - $${job.max_amount.toLocaleString()}` :
            'Salary not specified';

        const jobCard = `
            <div class="card job-card">
                <div class="card-body">
                    <h5 class="card-title">${job.title}</h5>
                    <h6 class="card-subtitle mb-2 text-muted">${job.company}</h6>
                    <p class="card-text">
                        <strong>Location:</strong> ${job.city}, ${job.state}<br>
                        <strong>Job Type:</strong> ${job.job_type || 'Not specified'}<br>
                        <span class="salary-info">${salaryInfo}</span>
                    </p>
                    <a href="${job.job_url}" class="btn btn-primary btn-sm" target="_blank">View Job</a>
                </div>
            </div>
        `;
        
        resultsDiv.append(jobCard);
    });
}

function showError(message) {
    $('#results').html(`
        <div class="alert alert-danger">
            ${message}
        </div>
    `);
}