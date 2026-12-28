import { useState } from "react"
import { CircleCheck, Copy, Check, LoaderCircle } from "lucide-react"

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Button } from "@/components/ui/button"
import { Separator } from "@/components/ui/separator"

import { createEndpoint } from "@/features/endpoints/services/endpointService"
import { getWebhookUrl } from "@/features/endpoints/utils/endpointUtils"

export default function CreateEndpointModal({ open, onOpenChange, onCreated }) {
  const [status, setStatus] = useState("form")
  const [name, setName] = useState("")
  const [endpoint, setEndpoint] = useState(null)
  const [error, setError] = useState("")
  const [copied, setCopied] = useState(false)
  const [copyError, setCopyError] = useState(false)

  function handleOpenChange(nextOpen) {
    if (!nextOpen) {
      setTimeout(() => {
        setStatus("form")
        setName("")
        setEndpoint(null)
        setError("")
        setCopied(false)
      }, 150)
    }
    onOpenChange(nextOpen)
  }

  async function handleSubmit(e) {
    e.preventDefault()
    const trimmed = name.trim()
    if (!trimmed) {
      setError("Please enter an endpoint name.")
      setStatus("error")
      return
    }

    try {
      setError("")
      setStatus("submitting")

      const created = await createEndpoint(trimmed)

      setEndpoint(created)
      setStatus("success")
      onCreated?.(created)
    } catch (err) {
      setStatus("error")
      setError(err?.message || "Failed to create endpoint. Please try again.")
    }
  }

  async function handleCopy() {
    if (!webhookUrl) return
    try {
      await navigator.clipboard.writeText(webhookUrl)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
        console.error("Failed to copy webhook URL:", err)
        setCopyError(true)
        setTimeout(() => setCopyError(false), 2000)
    }
  }

  const isForm = status === "form" || status === "error"
  const isSubmitting = status === "submitting"
  const isSuccess = status === "success" && endpoint
  const webhookUrl = endpoint ? getWebhookUrl(endpoint) : ""

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent
        className="overflow-hidden rounded-2xl p-6 sm:max-w-3xl"
        onInteractOutside={(e) => isSubmitting && e.preventDefault()}
        onEscapeKeyDown={(e) => isSubmitting && e.preventDefault()}
      >
        {isForm && (
          <form onSubmit={handleSubmit} className="space-y-4">
            <DialogHeader className="space-y-1 gap-0.1 leading-tight text-left">
              <DialogTitle className="text-xl font-bold">
                Create Endpoint
              </DialogTitle>
              <DialogDescription className="text-sm text-muted-foreground">
                Create a dedicated URL to receive and inspect incoming webhooks.
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-1.5">
              <Label htmlFor="endpoint-name" className="text-sm font-medium">
                Endpoint name
              </Label>
              <Input
                id="endpoint-name"
                placeholder="e.g. Stripe Testing"
                value={name}
                maxLength={100}
                onChange={(e) => {
                  setName(e.target.value)
                  if (status === "error") {
                    setError("")
                    setStatus("form")
                  }
                }}
                disabled={isSubmitting}
                autoFocus
              />
              {error ? (
                <p className="text-xs font-medium text-destructive">{error}</p>
              ) : (
                <p className="text-xs text-muted-foreground">
                  Choose a name that helps you identify this endpoint
                </p>
              )}
            </div>

            <DialogFooter className="gap-2 sm:gap-2">
              <Button
                type="button"
                variant="outline"
                onClick={() => handleOpenChange(false)}
                disabled={isSubmitting}
              >
                Cancel
              </Button>
              <Button type="submit" disabled={isSubmitting || !name.trim()}>
                {isSubmitting && (
                  <LoaderCircle className="mr-1.5 h-4 w-4 animate-spin" />
                )}
                Create endpoint
              </Button>
            </DialogFooter>
          </form>
        )}

        {isSuccess && (
          <div className="space-y-5">
            <DialogHeader className="space-y-1 text-left">
              <DialogTitle className="flex items-center gap-2 text-xl font-bold">
                <CircleCheck className="h-5 w-5 shrink-0" />
                Endpoint created
              </DialogTitle>
              <DialogDescription className="text-sm text-muted-foreground">
                Your new webhook endpoint is ready to receive requests.
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-1">
              <span className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
                Endpoint name
              </span>
              <p className="text-lg font-semibold">{endpoint.name}</p>
            </div>

            <div className="space-y-1.5">
              <span className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
                Your webhook URL
              </span>
              <div className="flex items-center gap-2 overflow-hidden rounded-lg border bg-muted/40 px-3 py-2">
                <code className="min-w-0 flex-1 truncate font-mono text-sm">
                  {webhookUrl}
                </code>
                <Button
                  type="button"
                  size="icon"
                  variant="ghost"
                  className="h-7 w-7 shrink-0"
                  onClick={handleCopy}
                  aria-label="Copy webhook URL"
                >
                  {copied ? (
                    <Check className="h-4 w-4" />
                  ) : (
                    <Copy className="h-4 w-4" />
                  )}
                </Button>
              </div>
              <p className="text-xs text-muted-foreground">
                Send HTTP requests to this URL to capture them in Relay.
              </p>
            </div>

            <div className="space-y-2 rounded-xl bg-muted/40 p-4">
              <h4 className="text-sm font-semibold">What&apos;s next?</h4>
              <ol className="list-inside list-decimal space-y-1 text-sm text-muted-foreground">
                <li>Copy your endpoint URL.</li>
                <li>Configure your webhook provider to send events here.</li>
                <li>Come back to Relay and inspect incoming requests.</li>
              </ol>
            </div>

            <DialogFooter className="mt-2 flex w-full items-center justify-end gap-2 border-0 bg-transparent p-0">
              <Button onClick={() => handleOpenChange(false)}>Done</Button>
            </DialogFooter>
          </div>
        )}
      </DialogContent>
    </Dialog>
  )
}
