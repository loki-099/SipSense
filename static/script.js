const form = document.getElementById('todo-form')
if (form) {
  const errorMsg = document.getElementById('error-message')
  const contentField = document.getElementById('content')
  const submitBtn = document.getElementById('submit-btn')
  const charNum = document.getElementById('char-num')
  const charFill = document.getElementById('char-fill')
  const charCount = document.getElementById('char-count')
  const maxLen = contentField ? contentField.maxLength : 280

  if (contentField) {
    contentField.addEventListener('input', () => {
      const len = contentField.value.length
      if (charNum) charNum.textContent = len
      if (charFill) charFill.style.width = `${(len / maxLen) * 100}%`
      if (charCount) {
        charCount.classList.remove('warning', 'danger')
        if (len > maxLen * 0.85) charCount.classList.add('warning')
        if (len >= maxLen) charCount.classList.add('danger')
      }
      if (charFill) {
        charFill.classList.remove('warning', 'danger')
        if (len > maxLen * 0.85) charFill.classList.add('warning')
        if (len >= maxLen) charFill.classList.add('danger')
      }
    })
  }

  form.addEventListener('submit', async (e) => {
    e.preventDefault()

    const content = contentField.value.trim()

    if (!content) {
      errorMsg.style.display = 'block'
      return
    }

    errorMsg.style.display = 'none'
    submitBtn.classList.add('loading')
    submitBtn.disabled = true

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
    } finally {
      submitBtn.classList.remove('loading')
      submitBtn.disabled = false
    }
  })
}
