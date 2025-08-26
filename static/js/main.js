// E-Connect Main JavaScript

document.addEventListener("DOMContentLoaded", () => {
  // Theme toggle functionality
  const themeToggle = document.getElementById("theme-toggle")
  const html = document.documentElement

  // Check for saved theme preference or default to light mode
  const savedTheme = localStorage.getItem("theme")
  if (savedTheme) {
    html.classList.toggle("dark", savedTheme === "dark")
  } else if (window.matchMedia("(prefers-color-scheme: dark)").matches) {
    html.classList.add("dark")
    localStorage.setItem("theme", "dark")
  }

  // Theme toggle event listener
  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      html.classList.toggle("dark")
      const isDark = html.classList.contains("dark")
      localStorage.setItem("theme", isDark ? "dark" : "light")
    })
  }

  // Auto-hide messages after 5 seconds
  const messages = document.getElementById("messages")
  if (messages) {
    setTimeout(() => {
      messages.style.opacity = "0"
      setTimeout(() => {
        messages.remove()
      }, 300)
    }, 5000)
  }

  // Notification management
  const notificationButtons = document.querySelectorAll("[data-notification-id]")
  notificationButtons.forEach((button) => {
    button.addEventListener("click", function () {
      const notificationId = this.dataset.notificationId
      markNotificationAsRead(notificationId)
    })
  })

  // Mark all notifications as read
  const markAllReadBtn = document.getElementById("mark-all-read")
  if (markAllReadBtn) {
    markAllReadBtn.addEventListener("click", () => {
      markAllNotificationsAsRead()
    })
  }

  // Form validation
  const forms = document.querySelectorAll("form[data-validate]")
  forms.forEach((form) => {
    form.addEventListener("submit", function (e) {
      if (!validateForm(this)) {
        e.preventDefault()
      }
    })
  })

  // Auto-save draft functionality
  const draftForms = document.querySelectorAll("form[data-auto-save]")
  draftForms.forEach((form) => {
    const inputs = form.querySelectorAll("input, textarea, select")
    inputs.forEach((input) => {
      input.addEventListener(
        "input",
        debounce(() => {
          saveDraft(form)
        }, 1000),
      )
    })

    // Load saved draft
    loadDraft(form)
  })

  // Confirm delete actions
  const deleteButtons = document.querySelectorAll("[data-confirm-delete]")
  deleteButtons.forEach((button) => {
    button.addEventListener("click", function (e) {
      const message = this.dataset.confirmDelete || "Êtes-vous sûr de vouloir supprimer cet élément ?"
      if (!confirm(message)) {
        e.preventDefault()
      }
    })
  })

  // File upload preview
  const fileInputs = document.querySelectorAll('input[type="file"][data-preview]')
  fileInputs.forEach((input) => {
    input.addEventListener("change", function () {
      previewFile(this)
    })
  })

  // Search functionality
  const searchInputs = document.querySelectorAll("[data-search]")
  searchInputs.forEach((input) => {
    input.addEventListener(
      "input",
      debounce(() => {
        performSearch(input)
      }, 300),
    )
  })

  // Infinite scroll
  const infiniteScrollContainers = document.querySelectorAll("[data-infinite-scroll]")
  infiniteScrollContainers.forEach((container) => {
    setupInfiniteScroll(container)
  })

  // Tooltips
  initializeTooltips()

  // Charts
  initializeCharts()
})

// Utility functions
function debounce(func, wait) {
  let timeout
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout)
      func(...args)
    }
    clearTimeout(timeout)
    timeout = setTimeout(later, wait)
  }
}

function getCookie(name) {
  let cookieValue = null
  if (document.cookie && document.cookie !== "") {
    const cookies = document.cookie.split(";")
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim()
      if (cookie.substring(0, name.length + 1) === name + "=") {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1))
        break
      }
    }
  }
  return cookieValue
}

// Notification functions
function markNotificationAsRead(notificationId) {
  fetch(`/notifications/${notificationId}/read/`, {
    method: "POST",
    headers: {
      "X-CSRFToken": getCookie("csrftoken"),
      "Content-Type": "application/json",
    },
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.status === "success") {
        const notificationElement = document.querySelector(`[data-notification-id="${notificationId}"]`)
        if (notificationElement) {
          notificationElement.classList.add("opacity-50")
        }
        updateNotificationCount()
      }
    })
    .catch((error) => console.error("Error:", error))
}

function markAllNotificationsAsRead() {
  fetch("/notifications/mark-all-read/", {
    method: "POST",
    headers: {
      "X-CSRFToken": getCookie("csrftoken"),
      "Content-Type": "application/json",
    },
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.status === "success") {
        const notifications = document.querySelectorAll("[data-notification-id]")
        notifications.forEach((notification) => {
          notification.classList.add("opacity-50")
        })
        updateNotificationCount()
      }
    })
    .catch((error) => console.error("Error:", error))
}

function updateNotificationCount() {
  const countElement = document.querySelector(".notification-count")
  if (countElement) {
    const currentCount = Number.parseInt(countElement.textContent) || 0
    const newCount = Math.max(0, currentCount - 1)
    countElement.textContent = newCount
    if (newCount === 0) {
      countElement.style.display = "none"
    }
  }
}

// Form validation
function validateForm(form) {
  let isValid = true
  const requiredFields = form.querySelectorAll("[required]")

  requiredFields.forEach((field) => {
    if (!field.value.trim()) {
      showFieldError(field, "Ce champ est requis")
      isValid = false
    } else {
      clearFieldError(field)
    }
  })

  // Email validation
  const emailFields = form.querySelectorAll('input[type="email"]')
  emailFields.forEach((field) => {
    if (field.value && !isValidEmail(field.value)) {
      showFieldError(field, "Adresse email invalide")
      isValid = false
    }
  })

  return isValid
}

function showFieldError(field, message) {
  clearFieldError(field)
  const errorDiv = document.createElement("div")
  errorDiv.className = "field-error text-red-600 text-sm mt-1"
  errorDiv.textContent = message
  field.parentNode.appendChild(errorDiv)
  field.classList.add("border-red-500")
}

function clearFieldError(field) {
  const existingError = field.parentNode.querySelector(".field-error")
  if (existingError) {
    existingError.remove()
  }
  field.classList.remove("border-red-500")
}

function isValidEmail(email) {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailRegex.test(email)
}

// Draft saving
function saveDraft(form) {
  const formData = new FormData(form)
  const draftData = {}

  for (const [key, value] of formData.entries()) {
    draftData[key] = value
  }

  const draftKey = `draft_${form.dataset.autoSave}`
  localStorage.setItem(draftKey, JSON.stringify(draftData))
}

function loadDraft(form) {
  const draftKey = `draft_${form.dataset.autoSave}`
  const savedDraft = localStorage.getItem(draftKey)

  if (savedDraft) {
    const draftData = JSON.parse(savedDraft)

    Object.keys(draftData).forEach((key) => {
      const field = form.querySelector(`[name="${key}"]`)
      if (field && !field.value) {
        field.value = draftData[key]
      }
    })
  }
}

// File preview
function previewFile(input) {
  const file = input.files[0]
  const previewContainer = document.getElementById(input.dataset.preview)

  if (file && previewContainer) {
    const reader = new FileReader()

    reader.onload = (e) => {
      if (file.type.startsWith("image/")) {
        previewContainer.innerHTML = `<img src="${e.target.result}" class="max-w-full h-auto rounded-lg" alt="Preview">`
      } else {
        previewContainer.innerHTML = `<div class="p-4 bg-gray-100 dark:bg-gray-700 rounded-lg">
                    <i class="fas fa-file text-2xl text-gray-500 dark:text-gray-400"></i>
                    <p class="text-sm text-gray-600 dark:text-gray-300 mt-2">${file.name}</p>
                </div>`
      }
    }

    reader.readAsDataURL(file)
  }
}

// Search functionality
function performSearch(input) {
  const query = input.value.trim()
  const searchUrl = input.dataset.search

  if (query.length >= 2) {
    fetch(`${searchUrl}?q=${encodeURIComponent(query)}`)
      .then((response) => response.json())
      .then((data) => {
        displaySearchResults(data, input)
      })
      .catch((error) => console.error("Search error:", error))
  }
}

function displaySearchResults(results, input) {
  const resultsContainer = document.getElementById(`${input.id}_results`)
  if (resultsContainer) {
    resultsContainer.innerHTML = ""

    results.forEach((result) => {
      const resultElement = document.createElement("div")
      resultElement.className = "p-2 hover:bg-gray-100 dark:hover:bg-gray-700 cursor-pointer"
      resultElement.innerHTML = `
                <div class="font-medium">${result.title}</div>
                <div class="text-sm text-gray-600 dark:text-gray-400">${result.description}</div>
            `
      resultElement.addEventListener("click", () => {
        window.location.href = result.url
      })
      resultsContainer.appendChild(resultElement)
    })
  }
}

// Infinite scroll
function setupInfiniteScroll(container) {
  let loading = false
  let page = 1

  window.addEventListener("scroll", () => {
    if (loading) return

    const { scrollTop, scrollHeight, clientHeight } = document.documentElement

    if (scrollTop + clientHeight >= scrollHeight - 5) {
      loading = true
      loadMoreContent(container, ++page).finally(() => {
        loading = false
      })
    }
  })
}

function loadMoreContent(container, page) {
  const url = new URL(window.location)
  url.searchParams.set("page", page)

  return fetch(url)
    .then((response) => response.text())
    .then((html) => {
      const parser = new DOMParser()
      const doc = parser.parseFromString(html, "text/html")
      const newItems = doc.querySelectorAll(container.dataset.infiniteScroll)

      newItems.forEach((item) => {
        container.appendChild(item)
      })
    })
}

// Tooltips
function initializeTooltips() {
  const tooltipElements = document.querySelectorAll("[data-tooltip]")

  tooltipElements.forEach((element) => {
    element.addEventListener("mouseenter", showTooltip)
    element.addEventListener("mouseleave", hideTooltip)
  })
}

function showTooltip(event) {
  const element = event.target
  const tooltipText = element.dataset.tooltip

  const tooltip = document.createElement("div")
  tooltip.className = "absolute z-50 px-2 py-1 text-sm text-white bg-gray-900 rounded shadow-lg tooltip"
  tooltip.textContent = tooltipText

  document.body.appendChild(tooltip)

  const rect = element.getBoundingClientRect()
  tooltip.style.left = rect.left + rect.width / 2 - tooltip.offsetWidth / 2 + "px"
  tooltip.style.top = rect.top - tooltip.offsetHeight - 5 + "px"
}

function hideTooltip() {
  const tooltip = document.querySelector(".tooltip")
  if (tooltip) {
    tooltip.remove()
  }
}

// Charts initialization
function initializeCharts() {
  // This function will be called from individual pages that need charts
  // Chart.js configurations will be handled in the respective templates
}

// Export functions for global use
window.EConnect = {
  markNotificationAsRead,
  markAllNotificationsAsRead,
  validateForm,
  saveDraft,
  loadDraft,
  debounce,
  getCookie,
}
