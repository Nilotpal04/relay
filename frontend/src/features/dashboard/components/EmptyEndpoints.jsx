import {Webhook, Plus} from "lucide-react"
import {
    Card,
    CardContent,
    CardDescription,
    CardHeader,
    CardTitle
} from "@/components/ui/card"
import { Button } from "@/components/ui/button"

export default function EmptyEndpointsCard({ onCreateClick }) {
    return (
        <Card className="w-full rounded-2xl">
            <CardHeader className="pb-2">
                <CardTitle className="text-xl font-semibold">
                    Your Workspace is empty
                </CardTitle>
                <CardDescription className="text-base text-muted-foreground">
                    Create your first endpoint to start capturing webhooks
                </CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col items-center justify-center py-16 text-center">
                <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-muted/60">
                    <Webhook className="h-8 w-8 text-foreground" />
                </div>

                <h3 className="text-xl font-bold tracking-tight">
                    No endpoints yet
                </h3>
                <p className="mt-1 max-w-sm text-sm text-muted-foreground tracking-tight">
                    Create your first endpoint to start capturing incoming requests.
                </p>

                <Button
                    onClick={onCreateClick}
                    variant="outline"
                    size="lg"
                    className="mt-5 h-11 rounded-xl border-2 px-6 text-base font-semibold shadow-sm gap-2 hover:bg-muted">
                    <Plus className="mr-1.5 h-5 w-5"/>
                        Create endpoint
                </Button>
            </CardContent>
        </Card>
    )
}
