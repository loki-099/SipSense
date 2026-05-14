// Only run feedback form logic if we're on the customer feedback form page
const form = document.getElementById('todo-form')
if (form) {
  const errorMsg = document.getElementById('error-message')
  const successMsg = document.getElementById('success-message')
  const contentField = document.getElementById('content')

  form.addEventListener('submit', async (e) => {
    e.preventDefault()

    const content = contentField.value.trim()

    // Validate content is not empty
    if (!content) {
      errorMsg.style.display = 'block'
      successMsg.style.display = 'none'
      return
    }

    errorMsg.style.display = 'none'

    try {
      const response = await fetch('/api/feedback', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ content: content }),
      })

      if (response.ok) {
        window.location.href = '/done'
      return
    }

    const errorData = await response.json()
    errorMsg.textContent = errorData.message || 'Failed to submit feedback.'
    errorMsg.style.display = 'block'
  } catch (error) {
    console.error('Error submitting feedback:', error)
    errorMsg.textContent = 'An error occurred. Please try again.'
    errorMsg.style.display = 'block'
  }
  })
}
